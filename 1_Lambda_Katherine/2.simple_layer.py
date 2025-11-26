import boto3
import zipfile
import os
import subprocess
import shutil


def create_and_publish_layer(
    layer_name: str = "requests-layer",
    requirements_file: str = "requirements.txt",
    session: boto3.Session = None,
    region: str = "us-east-1",
    runtime: str = "python3.11"
):
    """
    Create and publish a Lambda layer with dependencies from requirements.txt
    
    Args:
        layer_name: Name of the layer
        requirements_file: Path to requirements.txt file
        session: boto3 Session object
        region: AWS region
        runtime: Python runtime version
    """
    
    print(f"Creating Lambda layer '{layer_name}'...")
    
    # Step 1: Create temporary directory structure
    layer_dir = "python-layer"
    python_dir = os.path.join(layer_dir, "python")
    
    # Clean up if exists
    if os.path.exists(layer_dir):
        shutil.rmtree(layer_dir)
    
    os.makedirs(python_dir, exist_ok=True)
    
    # Step 2: Install dependencies
    print(f"Installing dependencies from {requirements_file}...")
    try:
        subprocess.run(
            [
                "python3", "-m", "pip", "install",
                "-r", requirements_file,
                "-t", python_dir,
                "--quiet"
            ],
            check=True
        )
        print("✓ Dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing dependencies: {e}")
        return
    
    # Step 3: Create zip file
    print("Creating layer zip file...")
    zip_filename = f"{layer_name}.zip"
    
    if os.path.exists(zip_filename):
        os.remove(zip_filename)
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(layer_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, layer_dir)
                zipf.write(file_path, arcname)
    
    print(f"✓ Layer zip created: {zip_filename}")
    
    # Step 4: Publish layer to AWS
    print(f"Publishing layer to AWS...")
    lambda_client = session.client('lambda', region_name=region) if session else boto3.client('lambda', region_name=region)
    
    try:
        with open(zip_filename, 'rb') as f:
            response = lambda_client.publish_layer_version(
                LayerName=layer_name,
                Description=f"Layer with dependencies from {requirements_file}",
                Content={'ZipFile': f.read()},
                CompatibleRuntimes=[runtime]
            )
        
        print("\n✓ Layer published successfully!")
        print(f"  Layer Name: {response['LayerArn'].split(':')[-2]}")
        print(f"  Layer ARN: {response['LayerVersionArn']}")
        print(f"  Version: {response['Version']}")
        
        # Cleanup
        print("\nCleaning up temporary files...")
        shutil.rmtree(layer_dir)
        os.remove(zip_filename)
        print("✓ Cleanup complete")
        
        return response['LayerVersionArn']
    
    except Exception as e:
        print(f"✗ Error publishing layer: {e}")
        # Cleanup on error
        if os.path.exists(layer_dir):
            shutil.rmtree(layer_dir)
        if os.path.exists(zip_filename):
            os.remove(zip_filename)
        return None


if __name__ == "__main__":
    import sys
    
    # Create session with profile
    profile_name = "study" if len(sys.argv) < 2 else sys.argv[1]
    
    try:
        session = boto3.Session(profile_name=profile_name)
        print(f"Using AWS profile: {profile_name}\n")
        
        # Create and publish layer
        layer_arn = create_and_publish_layer(
            layer_name="requests-layer",
            requirements_file="./1_lambda/requirements.txt",
            session=session
        )
        
        if layer_arn:
            print(f"\n✓ Ready to use! Layer ARN: {layer_arn}")
    
    except Exception as e:
        print(f"Error: {e}")
        print("\nUsage:")
        print("  python simple_layer.py                    # Uses 'study' profile")
        print("  python simple_layer.py my-profile         # Uses custom profile")
        print("\nMake sure requirements.txt exists with your dependencies!")
