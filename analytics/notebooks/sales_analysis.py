import pandas as pd
import boto3
import awswrangler as wr
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

def load_gold_data(bucket_name, table_name):
    """Load data from S3 gold layer"""
    
    path = f"s3://{bucket_name}/gold/sales/{table_name}/"
    
    try:
        df = wr.s3.read_parquet(path, dataset=True)
        print(f"✓ Loaded {table_name}: {len(df)} records")
        return df
    except Exception as e:
        print(f"✗ Error loading {table_name}: {e}")
        return None

def generate_sales_report():
    """Generate comprehensive sales report"""
    
    print("=" * 70)
    print("Sales Analytics Report")
    print("=" * 70)
    print(f"Generated: {datetime.now()}\n")
    
    bucket = os.getenv('S3_BUCKET_PROCESSED')
    
    if not bucket:
        print("✗ S3_BUCKET_PROCESSED not found in .env")
        return
    
    # Load data from gold layer
    print("\nLoading data from Gold Layer...")
    print("-" * 70)
    
    daily_sales = load_gold_data(bucket, 'daily_sales')
    product_perf = load_gold_data(bucket, 'product_performance')
    regional = load_gold_data(bucket, 'regional_analysis')
    customer = load_gold_data(bucket, 'customer_analysis')
    
    # Daily Sales Analysis
    if daily_sales is not None:
        print("\n" + "=" * 70)
        print("DAILY SALES TRENDS")
        print("=" * 70)
        
        print(f"\nTotal Revenue: ${daily_sales['total_revenue'].sum():,.2f}")
        print(f"Total Orders: {daily_sales['total_orders'].sum():,}")
        print(f"Average Daily Revenue: ${daily_sales['total_revenue'].mean():,.2f}")
        print(f"Peak Sales Day: {daily_sales.loc[daily_sales['total_revenue'].idxmax(), 'date']}")
        print(f"Peak Revenue: ${daily_sales['total_revenue'].max():,.2f}")
    
    # Product Performance
    if product_perf is not None:
        print("\n" + "=" * 70)
        print("TOP 5 PRODUCTS BY REVENUE")
        print("=" * 70)
        
        top_products = product_perf.head()
        for idx, row in top_products.iterrows():
            print(f"\n{idx+1}. {row['product']}")
            print(f"   Revenue: ${row['total_revenue']:,.2f}")
            print(f"   Orders: {row['total_orders']:,}")
            print(f"   Units Sold: {row['total_quantity']:,}")
    
    # Regional Analysis
    if regional is not None:
        print("\n" + "=" * 70)
        print("REGIONAL PERFORMANCE")
        print("=" * 70)
        
        regional_sorted = regional.sort_values('total_revenue', ascending=False)
        
        for idx, row in regional_sorted.iterrows():
            print(f"\n{row['country']} - {row['region']}")
            print(f"   Revenue: ${row['total_revenue']:,.2f}")
            print(f"   Orders: {row['total_orders']:,}")
    
    # Customer Analysis
    if customer is not None:
        print("\n" + "=" * 70)
        print("CUSTOMER INSIGHTS")
        print("=" * 70)
        
        print(f"\nTotal Customers: {len(customer):,}")
        print(f"Average Orders per Customer: {customer['total_orders'].mean():.2f}")
        print(f"Average Customer Value: ${customer['total_spent'].mean():,.2f}")
        print(f"Highest Spending Customer: {customer.loc[customer['total_spent'].idxmax(), 'customer_id']}")
        print(f"   Total Spent: ${customer['total_spent'].max():,.2f}")
        
        # Top 5 customers
        print("\nTop 5 Customers by Revenue:")
        top_customers = customer.nlargest(5, 'total_spent')
        for idx, row in top_customers.iterrows():
            print(f"   {row['customer_id']}: ${row['total_spent']:,.2f} ({row['total_orders']} orders)")
    
    print("\n" + "=" * 70)
    print("Report Complete! ✓")
    print("=" * 70)

def create_visualizations():
    """Create visualization charts"""
    
    print("\n" + "=" * 70)
    print("Creating Visualizations...")
    print("=" * 70)
    
    bucket = os.getenv('S3_BUCKET_PROCESSED')
    
    # Load data
    daily_sales = load_gold_data(bucket, 'daily_sales')
    product_perf = load_gold_data(bucket, 'product_performance')
    
    if daily_sales is not None:
        # Daily revenue trend
        plt.figure(figsize=(14, 6))
        plt.plot(daily_sales['date'], daily_sales['total_revenue'], marker='o', linewidth=2)
        plt.title('Daily Revenue Trend', fontsize=16, fontweight='bold')
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Revenue ($)', fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        # Save
        output_dir = 'analytics/outputs'
        os.makedirs(output_dir, exist_ok=True)
        plt.savefig(f'{output_dir}/daily_revenue_trend.png', dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_dir}/daily_revenue_trend.png")
        plt.close()
    
    if product_perf is not None:
        # Top products bar chart
        top_10 = product_perf.head(10)
        
        plt.figure(figsize=(12, 8))
        plt.barh(top_10['product'], top_10['total_revenue'], color='steelblue')
        plt.xlabel('Revenue ($)', fontsize=12)
        plt.title('Top 10 Products by Revenue', fontsize=16, fontweight='bold')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        
        # Save
        plt.savefig(f'{output_dir}/top_products.png', dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {output_dir}/top_products.png")
        plt.close()
    
    print("\n✓ All visualizations created!")

if __name__ == "__main__":
    # Generate report
    generate_sales_report()
    
    # Create visualizations
    create_visualizations()