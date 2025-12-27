import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def generate_sales_data(num_records=1000):
    """Generate sample e-commerce sales data"""
    
    # Set random seed for reproducibility
    np.random.seed(42)
    random.seed(42)
    
    # Generate date range
    start_date = datetime.now() - timedelta(days=30)
    dates = [start_date + timedelta(days=x) for x in range(30)]
    
    # Sample data
    products = ['Laptop', 'Phone', 'Tablet', 'Headphones', 'Keyboard', 
                'Mouse', 'Monitor', 'Webcam', 'Speaker', 'Charger']
    
    categories = ['Electronics', 'Accessories', 'Computers']
    
    regions = ['North', 'South', 'East', 'West', 'Central']
    
    countries = ['Egypt', 'UAE', 'Saudi Arabia', 'Kuwait', 'Qatar']
    
    # Generate records
    data = []
    for i in range(num_records):
        record = {
            'order_id': f'ORD-{1000 + i}',
            'order_date': random.choice(dates).strftime('%Y-%m-%d'),
            'product_name': random.choice(products),
            'category': random.choice(categories),
            'quantity': random.randint(1, 10),
            'unit_price': round(random.uniform(10, 1000), 2),
            'customer_id': f'CUST-{random.randint(1, 200)}',
            'region': random.choice(regions),
            'country': random.choice(countries),
            'payment_method': random.choice(['Credit Card', 'Debit Card', 'PayPal', 'Cash']),
            'shipping_cost': round(random.uniform(5, 50), 2),
            'discount_percent': random.choice([0, 5, 10, 15, 20, 25])
        }
        
        # Calculate total amount
        subtotal = record['quantity'] * record['unit_price']
        discount = subtotal * (record['discount_percent'] / 100)
        record['total_amount'] = round(subtotal - discount + record['shipping_cost'], 2)
        
        data.append(record)
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    return df

def save_data(df, output_dir='data'):
    """Save data to CSV files by date"""
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Group by date and save
    for date in df['order_date'].unique():
        date_df = df[df['order_date'] == date]
        filename = f"{output_dir}/sales_{date}.csv"
        date_df.to_csv(filename, index=False)
        print(f"✓ Generated: {filename} ({len(date_df)} records)")
    
    # Also save complete file
    complete_file = f"{output_dir}/sales_complete.csv"
    df.to_csv(complete_file, index=False)
    print(f"✓ Generated complete file: {complete_file} ({len(df)} records)")
    
    return df

if __name__ == "__main__":
    print("=" * 60)
    print("Generating Sample Sales Data...")
    print("=" * 60)
    
    # Generate data
    df = generate_sales_data(num_records=1000)
    
    # Display sample
    print("\nSample Data (first 5 records):")
    print(df.head())
    
    print("\nData Summary:")
    print(f"Total Records: {len(df)}")
    print(f"Date Range: {df['order_date'].min()} to {df['order_date'].max()}")
    print(f"Total Revenue: ${df['total_amount'].sum():,.2f}")
    
    # Save data
    print("\n" + "=" * 60)
    print("Saving Data Files...")
    print("=" * 60)
    save_data(df)
    
    print("\n" + "=" * 60)
    print("Data generation complete! ✓")
    print("=" * 60)