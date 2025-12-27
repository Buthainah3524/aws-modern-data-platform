import boto3
import pandas as pd
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

def test_aws_connection():
    """Test AWS connection"""
    try:
        # Get AWS region from environment
        region = os.getenv('AWS_REGION', 'us-east-1')
        
        # Create S3 client
        s3 = boto3.client('s3', region_name=region)
        
        # List buckets
        response = s3.list_buckets()
        
        print("✓ AWS Connection Successful!")
        print(f"✓ Found {len(response['Buckets'])} S3 buckets")
        
        return True
    except Exception as e:
        print(f"✗ AWS Connection Failed: {e}")
        return False

def test_pandas():
    """Test pandas installation"""
    try:
        df = pd.DataFrame({'test': [1, 2, 3]})
        print("✓ Pandas working!")
        print(f"✓ Pandas version: {pd.__version__}")
        return True
    except Exception as e:
        print(f"✗ Pandas test failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Testing Setup...")
    print("=" * 50)
    
    test_pandas()
    test_aws_connection()
    
    print("=" * 50)
    print("Setup test complete!")
    print("=" * 50)