import boto3


def attach_layer_to_lambda(
    function_name: str = "testing-lambda",
    layer_arn: str = None,
    session: boto3.Session = None,
    region: str = "us-east-1"
):
    """
    Attach a Lambda layer to an existing Lambda function
    
    Args:
        function_name: Name of the Lambda function
        layer_arn: ARN of the layer to attach
        session: boto3 Session object
        region: AWS region
    """
    
    if not layer_arn:
        print("Error: layer_arn is required")
        print("\nGet layer ARN from simple_layer.py output")
        return False
    
    # Validate that it's a layer ARN, not a function ARN
    if ':function:' in layer_arn:
        print("✗ Error: You provided a Function ARN instead of a Layer ARN!")
        print(f"   Function ARN: {layer_arn}")
        print("\n   Layer ARN should contain ':layer:' instead of ':function:'")
        print("   Get the correct Layer ARN by running: python3 simple_layer.py")
        return False
    
    if ':layer:' not in layer_arn:
        print("✗ Error: Invalid Layer ARN format!")
        print(f"   Provided: {layer_arn}")
        print("\n   Layer ARN should look like:")
        print("   arn:aws:lambda:us-east-1:123456789012:layer:requests-layer:1")
        print("\n   Get the correct Layer ARN by running: python3 simple_layer.py")
        return False
    
    print(f"Attaching layer to Lambda function '{function_name}'...")
    
    lambda_client = session.client('lambda', region_name=region) if session else boto3.client('lambda', region_name=region)
    
    try:
        # Get current function configuration
        print(f"Fetching current configuration...")
        current_config = lambda_client.get_function_configuration(FunctionName=function_name)
        
        # Get current layers (if any)
        current_layers = current_config.get('Layers', [])
        layer_arns = [layer['Arn'] for layer in current_layers]
        
        # Add new layer if not already attached
        if layer_arn not in layer_arns:
            layer_arns.append(layer_arn)
            print(f"Adding layer: {layer_arn}")
        else:
            print(f"Layer already attached!")
            return True
        
        # Update function configuration with new layers
        response = lambda_client.update_function_configuration(
            FunctionName=function_name,
            Layers=layer_arns
        )
        
        print("\n✓ Layer attached successfully!")
        print(f"  Function Name: {response['FunctionName']}")
        print(f"  Function ARN: {response['FunctionArn']}")
        print(f"  Attached Layers:")
        for layer in response['Layers']:
            print(f"    - {layer['Arn']}")
        
        return True
    
    except lambda_client.exceptions.ResourceNotFoundException:
        print(f"✗ Lambda function '{function_name}' not found")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def list_lambda_layers(
    function_name: str = "testing-lambda",
    session: boto3.Session = None,
    region: str = "us-east-1"
):
    """
    List all layers attached to a Lambda function
    
    Args:
        function_name: Name of the Lambda function
        session: boto3 Session object
        region: AWS region
    """
    
    lambda_client = session.client('lambda', region_name=region) if session else boto3.client('lambda', region_name=region)
    
    try:
        config = lambda_client.get_function_configuration(FunctionName=function_name)
        layers = config.get('Layers', [])
        
        if not layers:
            print(f"No layers attached to '{function_name}'")
        else:
            print(f"\nLayers attached to '{function_name}':")
            for i, layer in enumerate(layers, 1):
                print(f"  {i}. {layer['Arn']}")
        
        return layers
    
    except Exception as e:
        print(f"✗ Error: {e}")
        return []


if __name__ == "__main__":
    import sys
    
    try:
        # Get inputs from user
        print("="*60)
        print("Lambda Layer Attachment Tool")
        print("="*60 + "\n")
        
        function_name = input("Enter Lambda function name (default: testing-lambda): ").strip() or "testing-lambda"
        layer_arn = input("Enter Layer ARN: ").strip()
        
        if not layer_arn:
            print("✗ Layer ARN is required!")
            sys.exit(1)
        
        profile_name = input("Enter AWS profile name (default: study): ").strip() or "study"
        region = input("Enter AWS region (default: us-east-1): ").strip() or "us-east-1"
        
        print(f"\nUsing AWS profile: {profile_name}")
        print(f"Region: {region}\n")
        
        session = boto3.Session(profile_name=profile_name, region_name=region)
        
        # Attach layer to Lambda
        success = attach_layer_to_lambda(
            function_name=function_name,
            layer_arn=layer_arn,
            session=session,
            region=region
        )
        
        if success:
            print("\n" + "="*60)
            list_lambda_layers(function_name, session, region)
            print("="*60)
    
    except KeyboardInterrupt:
        print("\n\n✗ Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
