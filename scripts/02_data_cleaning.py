"""
INSIGHT GENERATOR - Phase 2: Data Cleaning
Portfolio Project by Queen Onyekanna

This script cleans the raw e-commerce data using best practices:
- Handles missing values strategically
- Removes duplicates
- Fixes data types
- Detects and treats outliers
- Standardizes formatting
"""

import pandas as pd
import numpy as np
from datetime import datetime
from config import RAW_DATA_PATH, CLEANED_DATA_PATH

print("=" * 70)
print("PHASE 2: DATA CLEANING")
print("=" * 70)

# Load raw data
print("\n📂 Loading raw data...")
df_raw = pd.read_csv(RAW_DATA_PATH)
print(f"✅ Loaded {len(df_raw)} records")

# Keep a copy for comparison
df = df_raw.copy()
initial_rows = len(df)

print("\n" + "=" * 70)
print("STEP 1: REMOVING DUPLICATES")
print("=" * 70)

duplicates_before = df.duplicated().sum()
print(f"\n🔍 Found {duplicates_before} duplicate rows")

# Remove duplicates (keep first occurrence)
df = df.drop_duplicates(keep='first')
duplicates_removed = initial_rows - len(df)

print(f"✅ Removed {duplicates_removed} duplicates")
print(f"📊 Remaining records: {len(df)}")

print("\n" + "=" * 70)
print("STEP 2: FIXING DATA TYPES")
print("=" * 70)

# Convert order_date from string to datetime
print("\n🔧 Converting order_date to datetime format...")
df['order_date'] = pd.to_datetime(df['order_date'])
print(f"✅ Converted successfully")
print(f"   Date range: {df['order_date'].min().date()} to {df['order_date'].max().date()}")

# Extract useful time features for analysis
df['order_year'] = df['order_date'].dt.year
df['order_month'] = df['order_date'].dt.month
df['order_month_name'] = df['order_date'].dt.month_name()
df['order_day_of_week'] = df['order_date'].dt.day_name()
df['order_quarter'] = df['order_date'].dt.quarter

print("✅ Created time-based features: year, month, day_of_week, quarter")

print("\n" + "=" * 70)
print("STEP 3: STANDARDIZING TEXT FORMATTING")
print("=" * 70)

# Fix category names (remove extra spaces)
print("\n🔧 Cleaning category names...")
df['category'] = df['category'].str.strip()
unique_categories_after = df['category'].nunique()
print(f"✅ Standardized category names")
print(f"   Unique categories: {unique_categories_after}")
print(f"   Categories: {sorted(df['category'].unique())}")

# Standardize other text columns
df['product'] = df['product'].str.strip()
df['region'] = df['region'].str.strip()
df['customer_type'] = df['customer_type'].str.strip()

print("✅ All text columns standardized")

print("\n" + "=" * 70)
print("STEP 4: DETECTING OUTLIERS")
print("=" * 70)

# Function to detect outliers using IQR method
def detect_outliers_iqr(data, column):
    Q1 = data[column].quantile(0.25)
    Q3 = data[column].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 3 * IQR  # Using 3*IQR for extreme outliers
    upper_bound = Q3 + 3 * IQR
    outliers = data[(data[column] < lower_bound) | (data[column] > upper_bound)]
    return outliers, lower_bound, upper_bound

# Check quantity outliers
print("\n🔍 Checking QUANTITY outliers...")
qty_outliers, qty_lower, qty_upper = detect_outliers_iqr(df, 'quantity')
print(f"   Found {len(qty_outliers)} outlier(s)")
print(f"   Normal range: {qty_lower:.0f} to {qty_upper:.0f}")
if len(qty_outliers) > 0:
    print(f"   Extreme values: {sorted(qty_outliers['quantity'].unique())}")

# Check unit_price outliers
print("\n🔍 Checking UNIT PRICE outliers...")
price_outliers, price_lower, price_upper = detect_outliers_iqr(df, 'unit_price')
print(f"   Found {len(price_outliers)} outlier(s)")
print(f"   Normal range:  to ")
if len(price_outliers) > 0:
    print(f"   Extreme values:  to ")

# Check discount outliers (discounts should be 0-1)
print("\n🔍 Checking DISCOUNT outliers...")
invalid_discounts = df[(df['discount'] < 0) | (df['discount'] > 1)]
print(f"   Found {len(invalid_discounts)} invalid discount(s) (outside 0-1 range)")
if len(invalid_discounts) > 0:
    print(f"   Invalid values: {sorted(invalid_discounts['discount'].dropna().unique())}")

print("\n⚠️  OUTLIER TREATMENT DECISION:")
print("   Strategy: CAP extreme values to reasonable bounds")
print("   Reason: These are likely data entry errors, not legitimate orders")

# Cap quantity at 50 (reasonable bulk order limit)
df.loc[df['quantity'] > 50, 'quantity'] = 50
print(f"\n✅ Capped {len(qty_outliers)} quantity values at 50")

# Cap unit_price at  (reasonable max for e-commerce)
df.loc[df['unit_price'] > 2000, 'unit_price'] = 2000
print(f"✅ Capped {len(price_outliers)} unit_price values at ")

# Fix invalid discounts (cap at 0-1 range)
df.loc[df['discount'] < 0, 'discount'] = 0
df.loc[df['discount'] > 1, 'discount'] = 1
print(f"✅ Fixed {len(invalid_discounts)} invalid discount values")

# Recalculate total_revenue after fixing outliers
df['total_revenue'] = df['unit_price'] * df['quantity'] * (1 - df['discount'].fillna(0))
print("✅ Recalculated total_revenue with corrected values")

print("\n" + "=" * 70)
print("STEP 5: HANDLING MISSING VALUES")
print("=" * 70)

print("\n📊 Missing Values Summary:")
missing_summary = df.isnull().sum()
missing_summary = missing_summary[missing_summary > 0]
for col, count in missing_summary.items():
    percentage = (count / len(df)) * 100
    print(f"   {col}: {count} ({percentage:.1f}%)")

# Strategy for each column with missing values
print("\n🔧 Missing Value Treatment Strategy:")

# 1. Discount: Fill with 0 (no discount)
print("\n   1. DISCOUNT:")
print("      Strategy: Fill with 0 (assume no discount when missing)")
print("      Reason: Most orders don't have discounts")
df['discount'].fillna(0, inplace=True)
print("      ✅ Filled successfully")

# 2. Rating: Fill with median (neutral approach)
print("\n   2. RATING:")
median_rating = df['rating'].median()
print(f"      Strategy: Fill with median ({median_rating})")
print("      Reason: Neutral approach - doesn't bias customer satisfaction")
df['rating'].fillna(median_rating, inplace=True)
print("      ✅ Filled successfully")

# 3. Shipping Cost: Fill with category-based median
print("\n   3. SHIPPING_COST:")
print("      Strategy: Fill with category-based median")
print("      Reason: Shipping varies by product type/weight")

# Calculate median shipping by category
category_shipping_median = df.groupby('category')['shipping_cost'].median()
print("      Category medians:")
for cat, med in category_shipping_median.items():
    print(f"         {cat}: ")

# Fill missing shipping costs
for category in df['category'].unique():
    mask = (df['category'] == category) & (df['shipping_cost'].isnull())
    df.loc[mask, 'shipping_cost'] = category_shipping_median[category]

print("      ✅ Filled successfully")

# Verify no missing values remain
print("\n✅ VERIFICATION: Missing values after treatment:")
remaining_missing = df.isnull().sum().sum()
print(f"   Total missing values: {remaining_missing}")

print("\n" + "=" * 70)
print("STEP 6: FINAL VALIDATION & QUALITY CHECKS")
print("=" * 70)

print("\n🔍 Data Quality Checks:")

# Check 1: No missing values
check1 = df.isnull().sum().sum() == 0
print(f"   ✅ No missing values: {check1}")

# Check 2: No duplicates
check2 = df.duplicated().sum() == 0
print(f"   ✅ No duplicates: {check2}")

# Check 3: Dates are valid datetime
check3 = df['order_date'].dtype == 'datetime64[ns]'
print(f"   ✅ Dates properly formatted: {check3}")

# Check 4: Discounts in valid range
check4 = ((df['discount'] >= 0) & (df['discount'] <= 1)).all()
print(f"   ✅ Discounts valid (0-1): {check4}")

# Check 5: Ratings in valid range
check5 = ((df['rating'] >= 1) & (df['rating'] <= 5)).all()
print(f"   ✅ Ratings valid (1-5): {check5}")

# Check 6: No negative values
check6 = (df[['quantity', 'unit_price', 'total_revenue', 'shipping_cost']] >= 0).all().all()
print(f"   ✅ No negative values: {check6}")

print("\n" + "=" * 70)
print("CLEANING SUMMARY")
print("=" * 70)

print(f"\n📊 Records:")
print(f"   Before: {initial_rows}")
print(f"   After:  {len(df)}")
print(f"   Removed: {initial_rows - len(df)}")

print(f"\n🧹 Actions Taken:")
print(f"   • Removed {duplicates_removed} duplicate rows")
print(f"   • Converted order_date to datetime")
print(f"   • Created 5 time-based features")
print(f"   • Standardized text formatting")
print(f"   • Capped extreme outliers")
print(f"   • Fixed {len(invalid_discounts)} invalid discounts")
print(f"   • Filled {missing_summary.sum()} missing values strategically")

print(f"\n💾 Saving cleaned data...")
df.to_csv(CLEANED_DATA_PATH, index=False)
print(f"✅ Saved to: {CLEANED_DATA_PATH}")

print("\n📈 Cleaned Dataset Info:")
print(f"   Rows: {len(df)}")
print(f"   Columns: {len(df.columns)}")
print(f"   Date Range: {df['order_date'].min().date()} to {df['order_date'].max().date()}")
print(f"   Categories: {', '.join(sorted(df['category'].unique()))}")
print(f"   Total Revenue: ")

print("\n" + "=" * 70)
print("✅ PHASE 2 COMPLETE - DATA CLEANING DONE!")
print("=" * 70)
print("\n💡 NEXT STEP: Phase 3 - Advanced Analysis & Insight Extraction")
