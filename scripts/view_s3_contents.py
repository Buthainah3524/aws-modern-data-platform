import boto3
import os
from dotenv import load_dotenv

load_dotenv()

s3 = boto3.client('s3')

# List all your buckets
print("=" * 70)
print("Your S3 Buckets:")
print("=" * 70)

buckets = s3.list_buckets()
for bucket in buckets['Buckets']:
    print(f"\n📦 {bucket['Name']}")
    
    # List contents
    try:
        response = s3.list_objects_v2(Bucket=bucket['Name'], MaxKeys=10)
        if 'Contents' in response:
            print(f"   Files: {len(response.get('Contents', []))}")
            for obj in response['Contents'][:5]:
                size_kb = obj['Size'] / 1024
                print(f"   • {obj['Key']} ({size_kb:.2f} KB)")
    except:
        pass

print("\n" + "=" * 70)