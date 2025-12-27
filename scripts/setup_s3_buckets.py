import boto3
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_s3_bucket(bucket_name, region='us-east-1'):
    """Create S3 bucket if it doesn't exist"""
    
    s3_client = boto3.client('s3', region_name=region)
    
    try:
        # Check if bucket exists
        s3_client.head_bucket(Bucket=bucket_name)
        print(f"✓ Bucket '{bucket_name}' already exists")
        return True
        
    except:
        try:
            # Create bucket
            if region == 'us-east-1':
                s3_client.create_bucket(Bucket=bucket_name)
            else:
                s3_client.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': region}
                )
            
            # Enable versioning
            s3_client.put_bucket_versioning(
                Bucket=bucket_name,
                VersioningConfiguration={'Status': 'Enabled'}
            )
            
            print(f"✓ Created bucket: {bucket_name}")
            return True
            
        except Exception as e:
            print(f"✗ Error creating bucket '{bucket_name}': {e}")
            return False

def create_bucket_structure(bucket_name):
    """Create folder structure in S3 bucket"""
    
    s3_client = boto3.client('s3')
    
    folders = [
        'bronze/sales/',           # Raw data
        'silver/sales/',           # Cleaned data
        'gold/sales/',             # Aggregated data
        'logs/',                   # Processing logs
        'temp/',                   # Temporary files
    ]
    
    for folder in folders:
        try:
            s3_client.put_object(Bucket=bucket_name, Key=folder)
            print(f"  ✓ Created folder: {folder}")
        except Exception as e:
            print(f"  ✗ Error creating folder '{folder}': {e}")

def setup_s3_infrastructure():
    """Setup complete S3 infrastructure"""
    
    # Get AWS account ID
    sts = boto3.client('sts')
    account_id = sts.get_caller_identity()['Account']
    
    # Generate unique bucket names
    timestamp = datetime.now().strftime('%Y%m%d')
    project_name = 'data-platform'
    
    buckets = {
        'raw': f"{project_name}-raw-{account_id}-{timestamp}",
        'processed': f"{project_name}-processed-{account_id}-{timestamp}",
        'analytics': f"{project_name}-analytics-{account_id}-{timestamp}",
    }
    
    print("=" * 70)
    print("Setting up S3 Infrastructure...")
    print("=" * 70)
    print(f"\nAWS Account ID: {account_id}")
    print(f"Region: {os.getenv('AWS_REGION', 'us-east-1')}")
    print()
    
    # Create buckets
    for purpose, bucket_name in buckets.items():
        print(f"\n[{purpose.upper()}]")
        if create_s3_bucket(bucket_name):
            print(f"Creating folder structure...")
            create_bucket_structure(bucket_name)
    
    # Save bucket names to .env
    print("\n" + "=" * 70)
    print("Updating .env file with bucket names...")
    print("=" * 70)
    
    env_content = f"""
# S3 Buckets (Auto-generated on {datetime.now()})
S3_BUCKET_RAW={buckets['raw']}
S3_BUCKET_PROCESSED={buckets['processed']}
S3_BUCKET_ANALYTICS={buckets['analytics']}
"""
    
    with open('.env', 'a') as f:
        f.write(env_content)
    
    print("✓ Bucket names saved to .env")
    
    print("\n" + "=" * 70)
    print("S3 Setup Complete! ✓")
    print("=" * 70)
    print("\nCreated Buckets:")
    for purpose, bucket_name in buckets.items():
        print(f"  • {purpose}: s3://{bucket_name}")
    
    return buckets

if __name__ == "__main__":
    try:
        buckets = setup_s3_infrastructure()
    except Exception as e:
        print(f"\n✗ Setup failed: {e}")
        print("\nMake sure:")
        print("  1. AWS credentials are configured (aws configure)")
        print("  2. You have permissions to create S3 buckets")