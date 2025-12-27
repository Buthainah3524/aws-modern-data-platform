import boto3
import json
import time
from datetime import datetime
from collections import defaultdict

class SalesDataConsumer:
    """Consume and analyze real-time sales data from Kinesis"""
    
    def __init__(self, stream_name='sales-data-stream'):
        self.kinesis = boto3.client('kinesis')
        self.stream_name = stream_name
        self.records_processed = 0
        self.total_revenue = 0
        self.product_counts = defaultdict(int)
        self.country_revenue = defaultdict(float)
    
    def get_shard_iterator(self):
        """Get shard iterator for reading stream"""
        
        # Get stream description
        response = self.kinesis.describe_stream(StreamName=self.stream_name)
        shard_id = response['StreamDescription']['Shards'][0]['ShardId']
        
        # Get shard iterator
        response = self.kinesis.get_shard_iterator(
            StreamName=self.stream_name,
            ShardId=shard_id,
            ShardIteratorType='LATEST'
        )
        
        return response['ShardIterator']
    
    def process_record(self, record):
        """Process a single record"""
        
        data = json.loads(record['Data'])
        
        self.records_processed += 1
        self.total_revenue += data['total_amount']
        self.product_counts[data['product']] += 1
        self.country_revenue[data['country']] += data['total_amount']
        
        return data
    
    def display_stats(self):
        """Display real-time statistics"""
        
        print("\n" + "=" * 70)
        print("📊 REAL-TIME ANALYTICS DASHBOARD")
        print("=" * 70)
        print(f"Records Processed: {self.records_processed}")
        print(f"Total Revenue: ${self.total_revenue:,.2f}")
        
        if self.product_counts:
            print("\n🏆 Top Products:")
            sorted_products = sorted(self.product_counts.items(), 
                                    key=lambda x: x[1], reverse=True)[:5]
            for product, count in sorted_products:
                print(f"  • {product}: {count} sales")
        
        if self.country_revenue:
            print("\n🌍 Revenue by Country:")
            sorted_countries = sorted(self.country_revenue.items(), 
                                     key=lambda x: x[1], reverse=True)
            for country, revenue in sorted_countries:
                print(f"  • {country}: ${revenue:,.2f}")
        
        print("=" * 70)
    
    def start_consuming(self, duration_seconds=120):
        """Start consuming data from stream"""
        
        print("\n" + "=" * 70)
        print("📡 STARTING REAL-TIME DATA CONSUMER")
        print("=" * 70)
        print(f"\nStream: {self.stream_name}")
        print(f"Duration: {duration_seconds} seconds")
        print("\nListening for data...\n")
        
        shard_iterator = self.get_shard_iterator()
        start_time = time.time()
        last_display = time.time()
        
        try:
            while time.time() - start_time < duration_seconds:
                # Get records
                response = self.kinesis.get_records(
                    ShardIterator=shard_iterator,
                    Limit=100
                )
                
                records = response['Records']
                
                # Process records
                for record in records:
                    data = self.process_record(record)
                    print(f"✓ Received: {data['product']} - ${data['total_amount']:.2f} - {data['country']}")
                
                # Update shard iterator
                shard_iterator = response['NextShardIterator']
                
                # Display stats every 10 seconds
                if time.time() - last_display > 10:
                    self.display_stats()
                    last_display = time.time()
                
                # Wait before next poll
                time.sleep(1)
        
        except KeyboardInterrupt:
            print("\n\n⏸️  Consumer stopped by user")
        
        # Final stats
        self.display_stats()
        
        print("\n✓ Consumer finished!")

def main():
    """Main consumer function"""
    
    consumer = SalesDataConsumer()
    
    # Consume for 2 minutes
    consumer.start_consuming(duration_seconds=120)

if __name__ == "__main__":
    main()