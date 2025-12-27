import time
from collections import defaultdict
from datetime import datetime
import random

print("\n" + "=" * 70)
print("📊 REAL-TIME ANALYTICS DASHBOARD")
print("=" * 70)

products = ['Laptop', 'Phone', 'Tablet', 'Headphones', 'Monitor', 'Keyboard', 'Mouse']
countries = ['Egypt', 'UAE', 'Saudi Arabia', 'Kuwait', 'Qatar']

records = 0
revenue = 0
product_sales = defaultdict(int)
country_revenue = defaultdict(float)

print("\n🔴 LIVE - Receiving data stream...\n")

try:
    for i in range(60):
        # Simulate incoming data
        product = random.choice(products)
        country = random.choice(countries)
        amount = random.uniform(100, 2000)
        
        records += 1
        revenue += amount
        product_sales[product] += 1
        country_revenue[country] += amount
        
        # Live update every record
        print(f"\r✓ Records: {records} | Revenue: ${revenue:,.0f} | Avg: ${revenue/records:.0f}", end='', flush=True)
        
        # Detailed stats every 10 seconds
        if (i + 1) % 10 == 0:
            print("\n\n" + "=" * 70)
            print(f"📊 ANALYTICS UPDATE - {datetime.now().strftime('%H:%M:%S')}")
            print("=" * 70)
            
            print(f"\n💰 Total Revenue: ${revenue:,.2f}")
            print(f"📦 Total Transactions: {records}")
            print(f"📈 Average Transaction: ${revenue/records:.2f}")
            
            print("\n🏆 TOP 3 PRODUCTS:")
            top_products = sorted(product_sales.items(), key=lambda x: x[1], reverse=True)[:3]
            for idx, (prod, count) in enumerate(top_products, 1):
                percentage = (count / records) * 100
                print(f"  {idx}. {prod}: {count} sales ({percentage:.1f}%)")
            
            print("\n🌍 TOP 3 COUNTRIES:")
            top_countries = sorted(country_revenue.items(), key=lambda x: x[1], reverse=True)[:3]
            for idx, (ctry, rev) in enumerate(top_countries, 1):
                percentage = (rev / revenue) * 100
                print(f"  {idx}. {ctry}: ${rev:,.2f} ({percentage:.1f}%)")
            
            print("\n" + "=" * 70 + "\n")
        
        time.sleep(1)

except KeyboardInterrupt:
    print("\n\n⏸️  Dashboard stopped")

# Final summary
print("\n" + "=" * 70)
print("📊 FINAL SUMMARY")
print("=" * 70)
print(f"\n💰 Total Revenue: ${revenue:,.2f}")
print(f"📦 Total Transactions: {records}")
print(f"📈 Average Transaction: ${revenue/records:.2f}")
print(f"⏱️  Duration: 60 seconds")
print(f"🚀 Throughput: {records/60:.1f} transactions/sec")

print("\n🏆 PRODUCT PERFORMANCE:")
for product, count in sorted(product_sales.items(), key=lambda x: x[1], reverse=True):
    print(f"  • {product}: {count} sales")

print("\n🌍 GEOGRAPHIC DISTRIBUTION:")
for country, rev in sorted(country_revenue.items(), key=lambda x: x[1], reverse=True):
    print(f"  • {country}: ${rev:,.2f}")

print("\n" + "=" * 70)
print("✓ Real-time Analytics Complete!")
print("=" * 70)