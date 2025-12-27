import pandas as pd
import boto3
import awswrangler as wr
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment
load_dotenv()

def read_from_s3(bucket_name, prefix='bronze/sales/'):
    """Read all CSV files from S3 bronze layer"""
    
    print(f"Reading data from s3://{bucket_name}/{prefix}")
    
    try:
        # Read all CSV files from S3
        path = f"s3://{bucket_name}/{prefix}"
        df = wr.s3.read_csv(path, dataset=True)
        
        print(f"✓ Loaded {len(df)} records")
        return df
        
    except Exception as e:
        print(f"✗ Error reading from S3: {e}")
        return None

def clean_data(df):
    """Clean and validate data"""
    
    print("\nCleaning data...")
    initial_count = len(df)
    
    # Remove duplicates
    df = df.drop_duplicates(subset=['order_id'])
    print(f"  • Removed {initial_count - len(df)} duplicates")
    
    # Remove null values in critical columns
    df = df.dropna(subset=['order_id', 'order_date', 'total_amount'])
    
    # Convert date column
    df['order_date'] = pd.to_datetime(df['order_date'])
    
    # Add processing metadata
    df['processed_at'] = datetime.now()
    df['data_quality_score'] = 100  # Can add more sophisticated scoring
    
    # Calculate additional metrics
    df['profit_margin'] = df['discount_percent']  # Simplified
    df['order_year'] = df['order_date'].dt.year
    df['order_month'] = df['order_date'].dt.month
    df['order_day'] = df['order_date'].dt.day
    
    print(f"✓ Cleaned data: {len(df)} records")
    
    return df

def write_to_s3_silver(df, bucket_name):
    """Write cleaned data to S3 silver layer"""
    
    print(f"\nWriting to s3://{bucket_name}/silver/sales/")
    
    try:
        # Write partitioned by year and month
        path = f"s3://{bucket_name}/silver/sales/"
        
        wr.s3.to_parquet(
            df=df,
            path=path,
            dataset=True,
            partition_cols=['order_year', 'order_month'],
            mode='overwrite'
        )
        
        print(f"✓ Wrote {len(df)} records to silver layer (Parquet format)")
        return True
        
    except Exception as e:
        print(f"✗ Error writing to S3: {e}")
        return False

def create_aggregations(df):
    """Create aggregated views for gold layer"""
    
    print("\nCreating aggregations...")
    
    aggregations = {}
    
    # Daily sales summary
    daily_sales = df.groupby('order_date').agg({
        'order_id': 'count',
        'total_amount': 'sum',
        'quantity': 'sum'
    }).reset_index()
    
    daily_sales.columns = ['date', 'total_orders', 'total_revenue', 'total_quantity']
    aggregations['daily_sales'] = daily_sales
    print(f"  ✓ Daily sales: {len(daily_sales)} records")
    
    # Product performance
    product_perf = df.groupby('product_name').agg({
        'order_id': 'count',
        'total_amount': 'sum',
        'quantity': 'sum'
    }).reset_index()
    
    product_perf.columns = ['product', 'total_orders', 'total_revenue', 'total_quantity']
    product_perf = product_perf.sort_values('total_revenue', ascending=False)
    aggregations['product_performance'] = product_perf
    print(f"  ✓ Product performance: {len(product_perf)} products")
    
    # Regional analysis
    regional = df.groupby(['country', 'region']).agg({
        'order_id': 'count',
        'total_amount': 'sum'
    }).reset_index()
    
    regional.columns = ['country', 'region', 'total_orders', 'total_revenue']
    aggregations['regional_analysis'] = regional
    print(f"  ✓ Regional analysis: {len(regional)} regions")
    
    # Customer analysis
    customer = df.groupby('customer_id').agg({
        'order_id': 'count',
        'total_amount': 'sum'
    }).reset_index()
    
    customer.columns = ['customer_id', 'total_orders', 'total_spent']
    customer['avg_order_value'] = customer['total_spent'] / customer['total_orders']
    aggregations['customer_analysis'] = customer
    print(f"  ✓ Customer analysis: {len(customer)} customers")
    
    return aggregations

def write_to_s3_gold(aggregations, bucket_name):
    """Write aggregated data to S3 gold layer"""
    
    print(f"\nWriting aggregations to s3://{bucket_name}/gold/sales/")
    
    for name, df in aggregations.items():
        try:
            path = f"s3://{bucket_name}/gold/sales/{name}/"
            
            wr.s3.to_parquet(
                df=df,
                path=path,
                dataset=True,
                mode='overwrite'
            )
            
            print(f"  ✓ Wrote {name}: {len(df)} records")
            
        except Exception as e:
            print(f"  ✗ Error writing {name}: {e}")

def run_etl_pipeline():
    """Run complete ETL pipeline"""
    
    print("=" * 70)
    print("Starting ETL Pipeline")
    print("=" * 70)
    print(f"Timestamp: {datetime.now()}\n")
    
    # Get bucket names
    bucket_raw = os.getenv('S3_BUCKET_RAW')
    bucket_processed = os.getenv('S3_BUCKET_PROCESSED')
    
    if not bucket_raw or not bucket_processed:
        print("✗ Bucket names not found in .env")
        return False
    
    # Step 1: Read from Bronze
    df = read_from_s3(bucket_raw)
    if df is None:
        return False
    
    # Step 2: Clean data (Silver)
    df_clean = clean_data(df)
    
    # Step 3: Write to Silver layer
    if not write_to_s3_silver(df_clean, bucket_processed):
        return False
    
    # Step 4: Create aggregations (Gold)
    aggregations = create_aggregations(df_clean)
    
    # Step 5: Write to Gold layer
    write_to_s3_gold(aggregations, bucket_processed)
    
    print("\n" + "=" * 70)
    print("ETL Pipeline Complete! ✓")
    print("=" * 70)
    
    # Summary
    print("\nPipeline Summary:")
    print(f"  • Input records: {len(df)}")
    print(f"  • Cleaned records: {len(df_clean)}")
    print(f"  • Aggregations created: {len(aggregations)}")
    print(f"  • Total revenue: ${df_clean['total_amount'].sum():,.2f}")
    
    return True

if __name__ == "__main__":
    try:
        run_etl_pipeline()
    except Exception as e:
        print(f"\n✗ Pipeline failed: {e}")