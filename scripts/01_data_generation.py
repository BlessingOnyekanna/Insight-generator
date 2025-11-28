"""
INSIGHT GENERATOR - E-commerce Sales Analytics
Portfolio Project by Blessing Onyekanna

Phase 1: Data Generation & Initial Exploration
This creates a realistic e-commerce dataset with real-world data quality issues
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from config import RAW_DATA_PATH

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

print("=" * 70)
print("INSIGHT GENERATOR - E-commerce Sales Analytics")
print("=" * 70)
print("\n📊 Phase 1: Generating Realistic E-commerce Dataset...\n")

# Generate realistic e-commerce data (12 months of transactions)
n_records = 5000

# Date range: Last 12 months
end_date = datetime.now()
start_date = end_date - timedelta(days=365)
dates = [start_date + timedelta(days=random.randint(0, 365)) for _ in range(n_records)]

# Product categories and realistic price ranges
products = {
    'Electronics': {'items': ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Smartwatch'], 
                   'price_range': (50, 1200)},
    'Clothing': {'items': ['T-Shirt', 'Jeans', 'Jacket', 'Dress', 'Shoes'], 
                'price_range': (15, 150)},
    'Home & Garden': {'items': ['Furniture', 'Decor', 'Kitchen Tools', 'Bedding', 'Plants'], 
                     'price_range': (10, 500)},
    'Books': {'items': ['Fiction', 'Non-Fiction', 'Educational', 'Comics', 'Magazines'], 
             'price_range': (5, 50)},
    'Sports': {'items': ['Gym Equipment', 'Sportswear', 'Bike', 'Yoga Mat', 'Supplements'], 
              'price_range': (10, 300)}
}

# Regions with different market characteristics
regions = ['North America', 'Europe', 'Asia', 'South America', 'Africa']
region_weights = [0.35, 0.30, 0.20, 0.10, 0.05]  # Realistic market distribution

# Customer segments
customer_types = ['New', 'Returning', 'VIP']
customer_weights = [0.30, 0.55, 0.15]

# Generate data
data = []
for i in range(n_records):
    # Select category and product
    category = random.choice(list(products.keys()))
    product = random.choice(products[category]['items'])
    
    # Generate price with some variation
    base_price = random.uniform(*products[category]['price_range'])
    
    # Quantity (most orders are 1-3 items, occasionally bulk)
    if random.random() < 0.85:
        quantity = random.randint(1, 3)
    else:
        quantity = random.randint(4, 10)  # Bulk orders
    
    # Calculate revenue
    unit_price = round(base_price, 2)
    total_revenue = round(unit_price * quantity, 2)
    
    # Add discount for some orders (seasonal sales, VIP customers)
    discount = 0
    if random.random() < 0.25:  # 25% of orders have discounts
        discount = round(random.uniform(0.05, 0.30), 2)  # 5-30% off
    
    final_revenue = round(total_revenue * (1 - discount), 2)
    
    # Region and customer type
    region = random.choices(regions, weights=region_weights)[0]
    customer_type = random.choices(customer_types, weights=customer_weights)[0]
    
    # Customer satisfaction (1-5 stars)
    # VIP customers tend to rate higher, influenced by discount
    if customer_type == 'VIP':
        rating = random.choices([3, 4, 5], weights=[0.1, 0.3, 0.6])[0]
    elif customer_type == 'Returning':
        rating = random.choices([2, 3, 4, 5], weights=[0.05, 0.15, 0.40, 0.40])[0]
    else:
        rating = random.choices([1, 2, 3, 4, 5], weights=[0.05, 0.10, 0.25, 0.35, 0.25])[0]
    
    # Shipping cost (varies by region and product weight/value)
    if category == 'Electronics' or category == 'Home & Garden':
        shipping = round(random.uniform(10, 30), 2)
    else:
        shipping = round(random.uniform(5, 15), 2)
    
    data.append({
        'order_id': f'ORD{str(i+1000).zfill(5)}',
        'order_date': dates[i],
        'category': category,
        'product': product,
        'quantity': quantity,
        'unit_price': unit_price,
        'total_revenue': final_revenue,
        'discount': discount,
        'region': region,
        'customer_type': customer_type,
        'rating': rating,
        'shipping_cost': shipping
    })

# Create DataFrame
df = pd.DataFrame(data)

# INTENTIONALLY INTRODUCE DATA QUALITY ISSUES (Real-world scenarios)
print("🔧 Introducing realistic data quality issues...\n")

# 1. Missing values (3-5% in various columns)
missing_indices_rating = np.random.choice(df.index, size=int(len(df) * 0.04), replace=False)
df.loc[missing_indices_rating, 'rating'] = np.nan

missing_indices_discount = np.random.choice(df.index, size=int(len(df) * 0.03), replace=False)
df.loc[missing_indices_discount, 'discount'] = np.nan

missing_indices_shipping = np.random.choice(df.index, size=int(len(df) * 0.02), replace=False)
df.loc[missing_indices_shipping, 'shipping_cost'] = np.nan

# 2. Duplicate entries (1-2%)
duplicate_rows = df.sample(n=int(len(df) * 0.015))
df = pd.concat([df, duplicate_rows], ignore_index=True)

# 3. Data type issues (some dates as strings)
df['order_date'] = df['order_date'].astype(str)

# 4. Outliers (data entry errors - some extreme values)
outlier_indices = np.random.choice(df.index, size=15, replace=False)
df.loc[outlier_indices[:5], 'quantity'] = np.random.randint(100, 500, size=5)  # Unrealistic quantities
df.loc[outlier_indices[5:10], 'unit_price'] = np.random.uniform(5000, 10000, size=5)  # Price errors
df.loc[outlier_indices[10:], 'discount'] = np.random.uniform(0.8, 1.2, size=5)  # Invalid discounts

# 5. Inconsistent formatting (some category names with extra spaces)
space_indices = np.random.choice(df.index, size=30, replace=False)
df.loc[space_indices, 'category'] = df.loc[space_indices, 'category'] + ' '

# Save raw dataset using config path
df.to_csv(RAW_DATA_PATH, index=False)

print("✅ Dataset Generated Successfully!")
print(f"📁 Saved as: {RAW_DATA_PATH}")
print(f"📊 Total Records: {len(df)}")
print("\n" + "=" * 70)
print("INITIAL DATA EXPLORATION")
print("=" * 70)

# Display basic information
print("\n1️⃣ Dataset Shape:")
print(f"   Rows: {df.shape[0]} | Columns: {df.shape[1]}")

print("\n2️⃣ Column Information:")
print(df.info())

print("\n3️⃣ First 10 Rows:")
print(df.head(10))

print("\n4️⃣ Basic Statistics:")
print(df.describe())

print("\n5️⃣ Missing Values Count:")
missing_summary = df.isnull().sum()
print(missing_summary[missing_summary > 0])

print("\n6️⃣ Duplicate Rows:")
print(f"   Found {df.duplicated().sum()} duplicate entries")

print("\n7️⃣ Unique Values per Column:")
for col in df.columns:
    if df[col].dtype == 'object':
        print(f"   {col}: {df[col].nunique()} unique values")

print("\n" + "=" * 70)
print("✅ PHASE 1 COMPLETE - Data Exploration Done!")
print("=" * 70)
print("\n💡 NEXT STEP: We'll clean this messy data in Phase 2")
print("   Issues to fix:")
print("   • Missing values")
print("   • Duplicate records")
print("   • Data type conversions")
print("   • Outlier detection & treatment")
print("   • Data formatting inconsistencies")