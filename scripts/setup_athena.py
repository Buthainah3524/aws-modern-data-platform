import boto3
import os
from dotenv import load_dotenv
import time

load_dotenv()

def create_athena_database():
    """Create Athena database"""
    
    athena = boto3.client('athena')
    s3_output = f"s3://{os.getenv('S3_BUCKET_ANALYTICS')}/athena-results/"
    
    print("=" * 70)
    print("Setting up AWS Athena")
    print("=" * 70)
    
    # Create database
    query = "CREATE DATABASE IF NOT EXISTS sales_analytics"
    
    print("\n1. Creating Athena database...")
    
    try:
        response = athena.start_query_execution(
            QueryString=query,
            ResultConfiguration={'OutputLocation': s3_output}
        )
        
        query_id = response['QueryExecutionId']
        
        # Wait for query to complete
        while True:
            result = athena.get_query_execution(QueryExecutionId=query_id)
            status = result['QueryExecution']['Status']['State']
            
            if status in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
                break
            
            time.sleep(1)
        
        if status == 'SUCCEEDED':
            print("✓ Database 'sales_analytics' created successfully")
            return True
        else:
            print(f"✗ Failed to create database: {status}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def create_athena_tables():
    """Create Athena tables for each Gold layer dataset"""
    
    athena = boto3.client('athena')
    s3_output = f"s3://{os.getenv('S3_BUCKET_ANALYTICS')}/athena-results/"
    bucket_processed = os.getenv('S3_BUCKET_PROCESSED')
    
    tables = {
        'daily_sales': f"""
            CREATE EXTERNAL TABLE IF NOT EXISTS sales_analytics.daily_sales (
                date DATE,
                total_orders BIGINT,
                total_revenue DOUBLE,
                total_quantity BIGINT
            )
            STORED AS PARQUET
            LOCATION 's3://{bucket_processed}/gold/sales/daily_sales/'
        """,
        
        'product_performance': f"""
            CREATE EXTERNAL TABLE IF NOT EXISTS sales_analytics.product_performance (
                product STRING,
                total_orders BIGINT,
                total_revenue DOUBLE,
                total_quantity BIGINT
            )
            STORED AS PARQUET
            LOCATION 's3://{bucket_processed}/gold/sales/product_performance/'
        """,
        
        'regional_analysis': f"""
            CREATE EXTERNAL TABLE IF NOT EXISTS sales_analytics.regional_analysis (
                country STRING,
                region STRING,
                total_orders BIGINT,
                total_revenue DOUBLE
            )
            STORED AS PARQUET
            LOCATION 's3://{bucket_processed}/gold/sales/regional_analysis/'
        """,
        
        'customer_analysis': f"""
            CREATE EXTERNAL TABLE IF NOT EXISTS sales_analytics.customer_analysis (
                customer_id STRING,
                total_orders BIGINT,
                total_spent DOUBLE,
                avg_order_value DOUBLE
            )
            STORED AS PARQUET
            LOCATION 's3://{bucket_processed}/gold/sales/customer_analysis/'
        """
    }
    
    print("\n2. Creating Athena tables...")
    print("-" * 70)
    
    for table_name, query in tables.items():
        print(f"\nCreating table: {table_name}...")
        
        try:
            response = athena.start_query_execution(
                QueryString=query,
                QueryExecutionContext={'Database': 'sales_analytics'},
                ResultConfiguration={'OutputLocation': s3_output}
            )
            
            query_id = response['QueryExecutionId']
            
            # Wait for query to complete
            while True:
                result = athena.get_query_execution(QueryExecutionId=query_id)
                status = result['QueryExecution']['Status']['State']
                
                if status in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
                    break
                
                time.sleep(1)
            
            if status == 'SUCCEEDED':
                print(f"  ✓ Table '{table_name}' created successfully")
            else:
                print(f"  ✗ Failed to create table '{table_name}': {status}")
                
        except Exception as e:
            print(f"  ✗ Error creating table '{table_name}': {e}")
    
    return True

def run_sample_queries():
    """Run sample Athena queries"""
    
    athena = boto3.client('athena')
    s3_output = f"s3://{os.getenv('S3_BUCKET_ANALYTICS')}/athena-results/"
    
    print("\n" + "=" * 70)
    print("Running Sample Queries")
    print("=" * 70)
    
    queries = {
        'Total Revenue': """
            SELECT SUM(total_revenue) as total_revenue
            FROM sales_analytics.daily_sales
        """,
        
        'Top 5 Products': """
            SELECT product, total_revenue
            FROM sales_analytics.product_performance
            ORDER BY total_revenue DESC
            LIMIT 5
        """,
        
        'Revenue by Country': """
            SELECT country, SUM(total_revenue) as revenue
            FROM sales_analytics.regional_analysis
            GROUP BY country
            ORDER BY revenue DESC
        """,
        
        'Top 3 Customers': """
            SELECT customer_id, total_spent
            FROM sales_analytics.customer_analysis
            ORDER BY total_spent DESC
            LIMIT 3
        """
    }
    
    for query_name, query in queries.items():
        print(f"\n📊 {query_name}:")
        print("-" * 70)
        
        try:
            response = athena.start_query_execution(
                QueryString=query,
                QueryExecutionContext={'Database': 'sales_analytics'},
                ResultConfiguration={'OutputLocation': s3_output}
            )
            
            query_id = response['QueryExecutionId']
            
            # Wait for query
            while True:
                result = athena.get_query_execution(QueryExecutionId=query_id)
                status = result['QueryExecution']['Status']['State']
                
                if status in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
                    break
                
                time.sleep(1)
            
            if status == 'SUCCEEDED':
                # Get results
                results = athena.get_query_results(QueryExecutionId=query_id)
                
                # Print results
                for row in results['ResultSet']['Rows']:
                    values = [col.get('VarCharValue', '') for col in row['Data']]
                    print("  " + " | ".join(values))
                    
        except Exception as e:
            print(f"  ✗ Error: {e}")

def main():
    """Main setup function"""
    
    print("\n" + "=" * 70)
    print("  AWS ATHENA SETUP")
    print("=" * 70)
    
    # Step 1: Create database
    if not create_athena_database():
        return
    
    # Step 2: Create tables
    create_athena_tables()
    
    # Step 3: Run sample queries
    run_sample_queries()
    
    print("\n" + "=" * 70)
    print("✓ Athena Setup Complete!")
    print("=" * 70)
    print("\nYou can now:")
    print("  1. Go to AWS Athena Console")
    print("  2. Select database: sales_analytics")
    print("  3. Run SQL queries on your data!")
    print()

if __name__ == "__main__":
    main()