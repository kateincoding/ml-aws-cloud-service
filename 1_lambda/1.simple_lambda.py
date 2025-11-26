import boto3
import zipfile
import os
import json
import time


def get_or_create_lambda_role(
    session: boto3.Session = None,
    role_name: str = 'lambda-execution-role',
    permissions: list = None
):
    """
    Get existing Lambda role or create one if it doesn't exist with custom permissions
    
    Args:
        session: boto3 Session object
        role_name: Name of the role to create/get
        permissions: List of permission types: ['s3', 'dynamodb', 'logs', 'sns', 'sqs']
                    Or list of full policy ARNs
    
    Returns:
        str: ARN of the Lambda execution role
    """
    iam_client = session.client('iam') if session else boto3.client('iam')
    
    # Default permissions
    if permissions is None:
        permissions = ['logs']
    
    # Map permission names to AWS managed policy ARNs
    permission_map = {
        'logs': 'arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole',
        's3': 'arn:aws:iam::aws:policy/AmazonS3FullAccess',
        's3-read': 'arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess',
        'sns': 'arn:aws:iam::aws:policy/AmazonSNSFullAccess',
        'sqs': 'arn:aws:iam::aws:policy/AmazonSQSFullAccess',
        'secretsmanager': 'arn:aws:iam::aws:policy/SecretsManagerReadWrite',
    }
    
    try:
        # Try to get existing role
        print(f"Checking for existing role '{role_name}'...")
        role = iam_client.get_role(RoleName=role_name)
        print(f"✓ Found existing role: {role['Role']['Arn']}")
        return role['Role']['Arn']
    
    except iam_client.exceptions.NoSuchEntityException:
        # Role doesn't exist, create it
        print(f"Role '{role_name}' not found. Creating...")
        
        trust_policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Principal": {
                        "Service": "lambda.amazonaws.com"
                    },
                    "Action": "sts:AssumeRole"
                }
            ]
        }
        
        try:
            # Create role
            response = iam_client.create_role(
                RoleName=role_name,
                AssumeRolePolicyDocument=json.dumps(trust_policy),
                Description='Role for Lambda execution'
            )
            role_arn = response['Role']['Arn']
            print(f"✓ Role created: {role_arn}")
            
            # Attach policies
            print(f"Attaching permissions: {permissions}")
            for permission in permissions:
                policy_arn = permission_map.get(permission, permission)
                
                try:
                    iam_client.attach_role_policy(
                        RoleName=role_name,
                        PolicyArn=policy_arn
                    )
                    print(f"  ✓ Attached: {permission}")
                except Exception as e:
                    print(f"  ✗ Failed to attach {permission}: {e}")
            
            # Wait for role to be available (AWS needs time to propagate)
            print("Espera del rol para AWS (toma 10 segundos aprox) evita error de que no hay rol al crear el lambda...")
            for i in range(10, 0, -1):
                print(f"  {i}...", end=" ", flush=True)
                time.sleep(1)
            print("\n✓ Role ready!")
            
            return role_arn
        
        except Exception as e:
            print(f"✗ Error creating role: {e}")
            raise


def create_lambda(
    function_name: str = "testing-lambda",
    session: boto3.Session = None,
    region: str = "eu-south-1",
    role_arn: str = None,
    role_name: str = 'first-lambda-execution-role',
    permissions: list = None
):
    """
    Create un simple lambda
    
    Args:
        function_name: Nombre de la funcion Lambda
        session: Se obtiene de la config del .aws mediante la boto3 
        region: AWS region, 
        role_arn: ARN dele IAM role para la ejecucion del Lambda (si no existe, se crea)
        role_name: Nombre del rol (si se crea uno nuevo)
        permissions: Lista de permisos que tendra el lambda: ['s3', 'dynamodb', 'logs', 'sns', 'sqs', 'secretsmanager']
    """
    
    # Get or create role if not provided
    if not role_arn:
        try:
            role_arn = get_or_create_lambda_role(session, role_name, permissions)
        except Exception as e:
            print(f"✗ Error getting or creating role: {e}")
            return
    
    # Step 1: Create a simple Python function
    print("Creating Lambda function code...")
    lambda_code = """def lambda_handler(event, context):
    return {
        'statusCode': 200,
        'body': 'Hola clase de infraestructura!'
    }
"""
    
    # Step 2: Create zip file
    print("Creating deployment package...")
    zip_file = "lambda_function.zip"
    with zipfile.ZipFile(zip_file, 'w') as z:
        z.writestr("lambda_function.py", lambda_code)
    
    # Step 3: Create Lambda function
    print(f"Creating Lambda function '{function_name}'...")
    lambda_client = session.client('lambda', region_name=region) if session else boto3.client('lambda', region_name=region)
    
    try:
        with open(zip_file, 'rb') as f:
            response = lambda_client.create_function(
                FunctionName=function_name,
                Runtime='python3.11',
                Role=role_arn,
                Handler='lambda_function.lambda_handler',
                Code={'ZipFile': f.read()},
                Description='Simple Lambda function'
            )
        
        print("\n✓ Lambda created successfully!")
        print(f"  Function ARN: {response['FunctionArn']}")
        print(f"  Function Name: {response['FunctionName']}")
        
        # Cleanup
        os.remove(zip_file)
        
    except lambda_client.exceptions.ResourceConflictException:
        print(f"✗ Lambda '{function_name}' already exists")
    except Exception as e:
        print(f"✗ Error: {e}")


if __name__ == "__main__":
    import sys
    
    # Create session with profile
    profile_name = "study" if len(sys.argv) < 2 else sys.argv[1]
    
    try:
        session = boto3.Session(profile_name=profile_name)
        print(f"Using AWS profile: {profile_name}")
        
        # Optional parameters
        role_arn = sys.argv[2] if len(sys.argv) > 2 else None
        
        # Define permissions for Lambda
        # Options: 's3', 's3-read', 'dynamodb', 'dynamodb-read', 'sns', 'sqs', 'secretsmanager', 'logs'
        permissions = ['logs', 's3']  # Add S3 permissions
        
        create_lambda(
            session=session,
            role_arn=role_arn,
            permissions=permissions
        )
    
    except Exception as e:
        print(f"Error: {e}")
        print("\nUsage:")
        print("  python simple_lambda.py                      # Uses 'study' profile with logs + S3 permissions")
        print("  python simple_lambda.py my-profile           # Uses custom profile")
        print("\nAvailable permissions:")
        print("  - logs (CloudWatch Logs)")
        print("  - s3 (S3 Full Access)")
        print("  - s3-read (S3 Read Only)")
        print("  - dynamodb (DynamoDB Full Access)")
        print("  - dynamodb-read (DynamoDB Read Only)")
        print("  - sns (SNS Full Access)")
        print("  - sqs (SQS Full Access)")
        print("  - secretsmanager (Secrets Manager)")
