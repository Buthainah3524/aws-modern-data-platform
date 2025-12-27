import boto3
import os
from dotenv import load_dotenv
import time

load_dotenv()

def create_kinesis_stream(stream_name='sales-data-stream'):
    """Create Kinesis Data Stream"""
    
    kinesis = boto3.client('kinesis')
    
    print("=" * 70)
    print("Setting up Kinesis Data Stream")
    print("=" * 70)
    
    try:
        # Check if stream exists
        response = kinesis.describe_stream(StreamName=stream_name)
        print(f"\n✓ Stream '{stream_name}' already exists")
        print(f"  Status: {response['StreamDescription']['StreamStatus']}")
        return True
        
    except kinesis.exceptions.ResourceNotFoundException:
        # Create new stream
        print(f"\n📡 Creating Kinesis stream: {stream_name}...")
        
        try:
            kinesis.create_stream(
                StreamName=stream_name,
                ShardCount=1
            )
            
            print("  ⏳ Waiting for stream to become active...")
            
            # Wait for stream to be active
            waiter = kinesis.get_waiter('stream_exists')
            waiter.wait(StreamName=stream_name)
            
            print(f"  ✓ Stream '{stream_name}' created successfully!")
            return True
            
        except Exception as e:
            print(f"  ✗ Error creating stream: {e}")
            return False
    
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def get_stream_info(stream_name='sales-data-stream'):
    """Get stream information"""
    
    kinesis = boto3.client('kinesis')
    
    try:
        response = kinesis.describe_stream(StreamName=stream_name)
        stream = response['StreamDescription']
        
        print("\n" + "=" * 70)
        print("📊 Stream Information")
        print("=" * 70)
        print(f"\nStream Name: {stream['StreamName']}")
        print(f"Status: {stream['StreamStatus']}")
        print(f"Shards: {len(stream['Shards'])}")
        print(f"Retention Period: {stream['RetentionPeriodHours']} hours")
        print(f"Stream ARN: {stream['StreamARN']}")
        
        return stream
        
    except Exception as e:
        print(f"✗ Error getting stream info: {e}")
        return None

def main():
    """Main setup function"""
    
    print("\n" + "=" * 70)
    print("  KINESIS STREAMING SETUP")
    print("=" * 70)
    
    stream_name = 'sales-data-stream'
    
    # Create stream
    if create_kinesis_stream(stream_name):
        # Get stream info
        get_stream_info(stream_name)
        
        print("\n" + "=" * 70)
        print("✓ Kinesis Setup Complete!")
        print("=" * 70)
        print("\nNext steps:")
        print("  1. Start streaming data")
        print("  2. Process data in real-time")
        print("  3. View live analytics")
    else:
        print("\n✗ Setup failed!")

if __name__ == "__main__":
    main()