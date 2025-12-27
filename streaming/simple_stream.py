import time
import random
from datetime import datetime

print("\n" + "=" * 70)
print("🚀 REAL-TIME DATA STREAM")
print("=" * 70)

products = ['Laptop', 'Phone', 'Tablet', 'Headphones', 'Monitor', 'Keyboard', 'Mouse']
countries = ['Egypt', 'UAE', 'Saudi Arabia', 'Kuwait', 'Qatar']

for i in range(30):
    product = random.choice(products)
    price = random.randint(100, 2000)
    country = random.choice(countries)
    
    print(f"✓ Sale #{i+1}: {product} - ${price} - {country} - {datetime.now().strftime('%H:%M:%S')}")
    
    time.sleep(1)

print("\n" + "=" * 70)
print("✓ Stream completed!")
print("=" * 70)