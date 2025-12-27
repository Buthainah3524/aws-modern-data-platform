import boto3
import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

def upload_file_to_s3(file_path, bucket_name, s3_key):
    """Upload a file to S3"""
    
    s3_client = boto3.client('s3')
    
    try:
        s3_client.upload_file(file_path, bucket_name, s3_key)
        print(f"  ✓ Uploaded: {s3_key}")
        return True
    except Exception as e:
        print(f"  ✗ Failed to upload {file_path}: {e}")
        return False

def upload_sales_data():
    """Upload all sales CSV files to S3 bronze layer"""
    
    # Get bucket name from environment
    bucket_name = os.getenv('S3_BUCKET_RAW')
    
    if not bucket_name:
        print("✗ S3_BUCKET_RAW not found in .env file")
        return False
    
    # Source directory
    data_dir = Path('ingestion/sample-data/data')
    
    if not data_dir.exists():
        print(f"✗ Data directory not found: {data_dir}")
        return False
    
    print("=" * 70)
    print("Uploading Sales Data to S3...")
    print("=" * 70)
    print(f"\nBucket: {bucket_name}")
    print(f"Source: {data_dir}")
    print()
    
    # Get all CSV files
    csv_files = list(data_dir.glob('*.csv'))
    
    if not csv_files:
        print("✗ No CSV files found")
        return False
    
    print(f"Found {len(csv_files)} files to upload\n")
    
    # Upload each file
    uploaded_count = 0
    for file_path in csv_files:
        # Create S3 key (path in bucket)
        # bronze/sales/year=2024/month=12/sales_2024-12-24.csv
        file_name = file_path.name
        
        # Extract date from filename if available
        if 'sales_' in file_name and file_name.endswith('.csv'):
            date_part = file_name.replace('sales_', '').replace('.csv', '')
            
            if date_part == 'complete':
                s3_key = f"bronze/sales/complete/{file_name}"
            else:
                try:
                    # Parse date
                    date_obj = datetime.strptime(date_part, '%Y-%m-%d')
                    year = date_obj.year
                    month = date_obj.month
                    
                    # Create partitioned path
                    s3_key = f"bronze/sales/year={year}/month={month:02d}/{file_name}"
                except:
                    s3_key = f"bronze/sales/other/{file_name}"
        else:
            s3_key = f"bronze/sales/other/{file_name}"
        
        # Upload
        if upload_file_to_s3(str(file_path), bucket_name, s3_key):
            uploaded_count += 1
    
    print("\n" + "=" * 70)
    print(f"Upload Complete! ✓")
    print("=" * 70)
    print(f"Successfully uploaded: {uploaded_count}/{len(csv_files)} files")
    print(f"\nView in AWS Console:")
    print(f"https://s3.console.aws.amazon.com/s3/buckets/{bucket_name}")
    
    return True

def list_s3_files(bucket_name, prefix='bronze/sales/'):
    """List files in S3 bucket"""
    
    s3_client = boto3.client('s3')
    
    try:
        response = s3_client.list_objects_v2(
            Bucket=bucket_name,
            Prefix=prefix
        )
        
        if 'Contents' in response:
            print(f"\nFiles in s3://{bucket_name}/{prefix}:")
            print("-" * 70)
            for obj in response['Contents']:
                size_kb = obj['Size'] / 1024
                print(f"  • {obj['Key']} ({size_kb:.2f} KB)")
            print("-" * 70)
            print(f"Total: {len(response['Contents'])} files")
        else:
            print(f"No files found in s3://{bucket_name}/{prefix}")
            
    except Exception as e:
        print(f"✗ Error listing files: {e}")

if __name__ == "__main__":
    # Upload data
    if upload_sales_data():
        # List uploaded files
        bucket_name = os.getenv('S3_BUCKET_RAW')
        list_s3_files(bucket_name)