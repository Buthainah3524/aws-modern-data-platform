import boto3
import pandas as pd
import time
import os
from dotenv import load_dotenv

load_dotenv()

class AthenaQueryRunner:
    """Easy Athena query runner"""
    
    def __init__(self):
        self.athena = boto3.client('athena')
        self.s3_output = f"s3://{os.getenv('S3_BUCKET_ANALYTICS')}/athena-results/"
        self.database = 'sales_analytics'
    
    def run_query(self, query, description="Query"):
        """Run Athena query and return results as DataFrame"""
        
        print(f"\n🔍 Running: {description}")
        print("-" * 70)
        
        try:
            # Start query execution
            response = self.athena.start_query_execution(
                QueryString=query,
                QueryExecutionContext={'Database': self.database},
                ResultConfiguration={'OutputLocation': self.s3_output}
            )
            
            query_id = response['QueryExecutionId']
            
            # Wait for completion
            while True:
                result = self.athena.get_query_execution(QueryExecutionId=query_id)
                status = result['QueryExecution']['Status']['State']
                
                if status in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
                    break
                
                time.sleep(0.5)
            
            if status == 'SUCCEEDED':
                # Get results
                results = self.athena.get_query_results(QueryExecutionId=query_id)
                
                # Convert to DataFrame
                columns = [col['Label'] for col in results['ResultSet']['ResultSetMetadata']['ColumnInfo']]
                
                rows = []
                for row in results['ResultSet']['Rows'][1:]:  # Skip header
                    rows.append([col.get('VarCharValue', '') for col in row['Data']])
                
                df = pd.DataFrame(rows, columns=columns)
                
                print(f"✓ Query completed - {len(df)} rows returned")
                return df
            else:
                print(f"✗ Query failed: {status}")
                return None
                
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def show_example_queries(self):
        """Show example queries"""
        
        print("=" * 70)
        print("  EXAMPLE ATHENA QUERIES")
        print("=" * 70)
        
        # Query 1: Daily revenue trend
        print("\n1️⃣ Daily Revenue Trend (Last 7 Days)")
        query1 = """
        SELECT date, total_revenue, total_orders
        FROM daily_sales
        ORDER BY date DESC
        LIMIT 7
        """
        df1 = self.run_query(query1, "Daily Revenue")
        if df1 is not None:
            print(df1.to_string(index=False))
        
        # Query 2: Top products by revenue
        print("\n\n2️⃣ Top 5 Products by Revenue")
        query2 = """
        SELECT product, 
               CAST(total_revenue AS DECIMAL(10,2)) as revenue,
               total_orders as orders
        FROM product_performance
        ORDER BY total_revenue DESC
        LIMIT 5
        """
        df2 = self.run_query(query2, "Top Products")
        if df2 is not None:
            print(df2.to_string(index=False))
        
        # Query 3: Revenue by region
        print("\n\n3️⃣ Revenue by Region")
        query3 = """
        SELECT country,
               COUNT(*) as regions,
               SUM(total_revenue) as total_revenue
        FROM regional_analysis
        GROUP BY country
        ORDER BY total_revenue DESC
        """
        df3 = self.run_query(query3, "Regional Revenue")
        if df3 is not None:
            print(df3.to_string(index=False))
        
        # Query 4: Customer segments
        print("\n\n4️⃣ Customer Segments")
        query4 = """
        SELECT 
            CASE 
                WHEN total_spent > 2000 THEN 'VIP'
                WHEN total_spent > 1000 THEN 'Premium'
                WHEN total_spent > 500 THEN 'Regular'
                ELSE 'New'
            END as segment,
            COUNT(*) as customer_count,
            AVG(total_spent) as avg_spent
        FROM customer_analysis
        GROUP BY 1
        ORDER BY avg_spent DESC
        """
        df4 = self.run_query(query4, "Customer Segments")
        if df4 is not None:
            print(df4.to_string(index=False))
        
        # Query 5: Product performance summary
        print("\n\n5️⃣ Product Performance Summary")
        query5 = """
        SELECT 
            COUNT(*) as total_products,
            SUM(total_revenue) as total_revenue,
            AVG(total_revenue) as avg_revenue_per_product,
            MAX(total_revenue) as highest_product_revenue
        FROM product_performance
        """
        df5 = self.run_query(query5, "Product Summary")
        if df5 is not None:
            print(df5.to_string(index=False))

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("  ATHENA QUERY RUNNER")
    print("=" * 70)
    
    runner = AthenaQueryRunner()
    runner.show_example_queries()
    
    print("\n" + "=" * 70)
    print("✓ All queries completed!")
    print("=" * 70)
    print("\nYou can now write your own SQL queries!")
    print("Use: runner.run_query('YOUR SQL HERE', 'Description')")