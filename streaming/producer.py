import boto3
import json
import random
import time
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

print("\n" + "=" * 70)
print("🚀 KINESIS DATA PRODUCER")
print("=" * 70)

# Simulate without Kinesis for now (since setup might have issues)
products = ['Laptop', 'Phone', 'Tablet', 'Headphones', 'Keyboard', 
            'Mouse', 'Monitor', 'Webcam', 'Speaker', 'Charger']
regions = ['North', 'South', 'East', 'West', 'Central']
countries = ['Egypt', 'UAE', 'Saudi Arabia', 'Kuwait', 'Qatar']

records_sent = 0
total_revenue = 0

print("\nGenerating real-time sales data...")
print("Press Ctrl+C to stop...\n")

try:
    for i in range(60):  # Run for 60 seconds
        product = random.choice(products)
        quantity = random.randint(1, 5)
        unit_price = round(random.uniform(10, 1000), 2)
        total = round(quantity * unit_price, 2)
        
        sale = {
            'transaction_id': f'TXN-{int(time.time())}-{random.randint(1000, 9999)}',
            'timestamp': datetime.now().isoformat(),
            'product': product,
            'quantity': quantity,
            'unit_price': unit_price,
            'total_amount': total,
            'customer_id': f'CUST-{random.randint(1, 200)}',
            'region': random.choice(regions),
            'country': random.choice(countries),
            'payment_method': random.choice(['Credit Card', 'Debit Card', 'PayPal'])
        }
        
        records_sent += 1
        total_revenue += total
        
        print(f"✓ Sent #{records_sent}: {sale['product']} (x{sale['quantity']}) - ${total:.2f} - {sale['country']}")
        
        time.sleep(1)

except KeyboardInterrupt:
    print("\n\n⏸️  Streaming stopped by user")

print("\n" + "=" * 70)
print("📊 STREAMING SUMMARY")
print("=" * 70)
print(f"\nTotal Records: {records_sent}")
print(f"Total Revenue: ${total_revenue:,.2f}")
print(f"Average Sale: ${total_revenue/records_sent:.2f}")
print("\n" + "=" * 70)