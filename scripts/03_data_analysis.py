"""
INSIGHT GENERATOR - Phase 3: Advanced Analysis
Portfolio Project by Queen Onyekanna

This script performs advanced analysis and extracts actionable business insights:
- Revenue trends and seasonality
- Customer segmentation (RFM analysis)
- Product performance analysis
- Regional insights
- Correlation analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from config import CLEANED_DATA_PATH, VISUALIZATIONS_DIR

print("=" * 70)
print("PHASE 3: ADVANCED ANALYSIS & INSIGHT EXTRACTION")
print("=" * 70)

# Load cleaned data
print("\n📂 Loading cleaned data...")
df = pd.read_csv(CLEANED_DATA_PATH)
df['order_date'] = pd.to_datetime(df['order_date'])
print(f"✅ Loaded {len(df)} clean records")

# Set matplotlib style
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

print("\n" + "=" * 70)
print("ANALYSIS 1: REVENUE TRENDS & SEASONALITY")
print("=" * 70)

# Monthly revenue analysis
monthly_revenue = df.groupby(['order_year', 'order_month']).agg({
    'total_revenue': 'sum',
    'order_id': 'count'
}).reset_index()
monthly_revenue.columns = ['year', 'month', 'revenue', 'order_count']
monthly_revenue['avg_order_value'] = monthly_revenue['revenue'] / monthly_revenue['order_count']

print("\n📈 Monthly Revenue Summary:")
print(monthly_revenue.to_string(index=False))

# Find best and worst months
best_month = monthly_revenue.loc[monthly_revenue['revenue'].idxmax()]
worst_month = monthly_revenue.loc[monthly_revenue['revenue'].idxmin()]

print(f"\n🏆 Best Performing Month:")
print(f"   {int(best_month['year'])}-{int(best_month['month']):02d}:  ({int(best_month['order_count'])} orders)")

print(f"\n📉 Lowest Performing Month:")
print(f"   {int(worst_month['year'])}-{int(worst_month['month']):02d}:  ({int(worst_month['order_count'])} orders)")

# Calculate month-over-month growth
monthly_revenue['revenue_growth'] = monthly_revenue['revenue'].pct_change() * 100

print(f"\n📊 Average Month-over-Month Growth: {monthly_revenue['revenue_growth'].mean():.2f}%")

# Visualization: Revenue Trends
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

# Plot 1: Monthly Revenue
ax1.plot(range(len(monthly_revenue)), monthly_revenue['revenue'], 
         marker='o', linewidth=2, markersize=8, color='#2E86AB', label='Total Revenue')
ax1.fill_between(range(len(monthly_revenue)), monthly_revenue['revenue'], alpha=0.3, color='#2E86AB')
ax1.set_xlabel('Month', fontsize=12, fontweight='bold')
ax1.set_ylabel('Revenue ($)', fontsize=12, fontweight='bold')
ax1.set_title('Monthly Revenue Trend', fontsize=14, fontweight='bold', pad=20)
ax1.grid(True, alpha=0.3)
ax1.legend()

# Format y-axis to show currency
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'K'))

# Plot 2: Average Order Value
ax2.bar(range(len(monthly_revenue)), monthly_revenue['avg_order_value'], 
        color='#A23B72', alpha=0.7, edgecolor='black')
ax2.set_xlabel('Month', fontsize=12, fontweight='bold')
ax2.set_ylabel('Avg Order Value ($)', fontsize=12, fontweight='bold')
ax2.set_title('Average Order Value by Month', fontsize=14, fontweight='bold', pad=20)
ax2.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig(VISUALIZATIONS_DIR / 'revenue_trends.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ Saved: revenue_trends.png")

print("\n" + "=" * 70)
print("ANALYSIS 2: CUSTOMER SEGMENTATION (RFM)")
print("=" * 70)

# Calculate RFM metrics
reference_date = df['order_date'].max() + pd.Timedelta(days=1)

rfm = df.groupby('customer_type').agg({
    'order_date': lambda x: (reference_date - x.max()).days,  # Recency
    'order_id': 'count',  # Frequency
    'total_revenue': 'sum'  # Monetary
}).reset_index()

rfm.columns = ['customer_type', 'recency', 'frequency', 'monetary']
rfm['avg_order_value'] = rfm['monetary'] / rfm['frequency']

print("\n👥 Customer Segment Performance:")
print(rfm.to_string(index=False))

# Calculate customer lifetime value
total_customers_estimate = len(df) / rfm['frequency'].mean()
rfm['customer_count_estimate'] = (rfm['frequency'] / rfm['frequency'].sum() * total_customers_estimate).round(0)
rfm['avg_revenue_per_customer'] = rfm['monetary'] / rfm['customer_count_estimate']

print("\n💰 Customer Lifetime Value Estimates:")
for idx, row in rfm.iterrows():
    print(f"   {row['customer_type']}:  per customer")

# Visualization: Customer Segments
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

# Plot 1: Revenue by Customer Type
colors = ['#F18F01', '#C73E1D', '#6A994E']
ax1.bar(rfm['customer_type'], rfm['monetary'], color=colors, edgecolor='black', linewidth=1.5)
ax1.set_ylabel('Total Revenue ($)', fontsize=11, fontweight='bold')
ax1.set_title('Total Revenue by Customer Type', fontsize=12, fontweight='bold')
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'K'))
ax1.grid(True, alpha=0.3, axis='y')

# Plot 2: Order Frequency
ax2.bar(rfm['customer_type'], rfm['frequency'], color=colors, edgecolor='black', linewidth=1.5)
ax2.set_ylabel('Number of Orders', fontsize=11, fontweight='bold')
ax2.set_title('Order Frequency by Customer Type', fontsize=12, fontweight='bold')
ax2.grid(True, alpha=0.3, axis='y')

# Plot 3: Average Order Value
ax3.bar(rfm['customer_type'], rfm['avg_order_value'], color=colors, edgecolor='black', linewidth=1.5)
ax3.set_ylabel('Average Order Value ($)', fontsize=11, fontweight='bold')
ax3.set_title('Average Order Value by Customer Type', fontsize=12, fontweight='bold')
ax3.grid(True, alpha=0.3, axis='y')

# Plot 4: Customer Distribution (Pie)
ax4.pie(rfm['frequency'], labels=rfm['customer_type'], autopct='%1.1f%%',
        colors=colors, startangle=90, textprops={'fontsize': 11, 'fontweight': 'bold'})
ax4.set_title('Order Distribution by Customer Type', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig(VISUALIZATIONS_DIR / 'customer_segments.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ Saved: customer_segments.png")

print("\n" + "=" * 70)
print("ANALYSIS 3: PRODUCT PERFORMANCE MATRIX")
print("=" * 70)

# Category performance
category_performance = df.groupby('category').agg({
    'total_revenue': ['sum', 'mean'],
    'order_id': 'count',
    'rating': 'mean',
    'discount': 'mean'
}).round(2)

category_performance.columns = ['total_revenue', 'avg_revenue', 'order_count', 'avg_rating', 'avg_discount']
category_performance = category_performance.sort_values('total_revenue', ascending=False)

print("\n📦 Category Performance:")
print(category_performance)

# Calculate revenue share
category_performance['revenue_share'] = (category_performance['total_revenue'] / 
                                         category_performance['total_revenue'].sum() * 100).round(1)

print("\n📊 Revenue Share by Category:")
for cat, share in category_performance['revenue_share'].items():
    print(f"   {cat}: {share}%")

# Visualization: Category Performance
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Plot 1: Revenue by Category
categories = category_performance.index
revenues = category_performance['total_revenue']
colors_cat = plt.cm.viridis(np.linspace(0, 1, len(categories)))

bars = ax1.barh(categories, revenues, color=colors_cat, edgecolor='black', linewidth=1.5)
ax1.set_xlabel('Total Revenue ($)', fontsize=11, fontweight='bold')
ax1.set_title('Revenue by Product Category', fontsize=12, fontweight='bold')
ax1.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'K'))
ax1.grid(True, alpha=0.3, axis='x')

# Add value labels
for bar in bars:
    width = bar.get_width()
    ax1.text(width, bar.get_y() + bar.get_height()/2, 
             f'K', ha='left', va='center', fontsize=9, fontweight='bold')

# Plot 2: Rating vs Revenue Scatter
scatter = ax2.scatter(category_performance['avg_rating'], 
                     category_performance['total_revenue'],
                     s=category_performance['order_count']*2,
                     c=range(len(categories)), cmap='viridis',
                     alpha=0.6, edgecolors='black', linewidth=2)

for i, cat in enumerate(categories):
    ax2.annotate(cat, (category_performance.loc[cat, 'avg_rating'], 
                       category_performance.loc[cat, 'total_revenue']),
                fontsize=9, fontweight='bold')

ax2.set_xlabel('Average Rating', fontsize=11, fontweight='bold')
ax2.set_ylabel('Total Revenue ($)', fontsize=11, fontweight='bold')
ax2.set_title('Rating vs Revenue (Size = Order Count)', fontsize=12, fontweight='bold')
ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'K'))
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(VISUALIZATIONS_DIR / 'category_performance.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ Saved: category_performance.png")

print("\n" + "=" * 70)
print("ANALYSIS 4: REGIONAL INSIGHTS")
print("=" * 70)

# Regional analysis
regional_analysis = df.groupby('region').agg({
    'total_revenue': ['sum', 'mean'],
    'order_id': 'count',
    'rating': 'mean',
    'shipping_cost': 'mean'
}).round(2)

regional_analysis.columns = ['total_revenue', 'avg_order_value', 'order_count', 'avg_rating', 'avg_shipping']
regional_analysis = regional_analysis.sort_values('total_revenue', ascending=False)

print("\n🌍 Regional Performance:")
print(regional_analysis)

# Calculate market share
regional_analysis['market_share'] = (regional_analysis['total_revenue'] / 
                                     regional_analysis['total_revenue'].sum() * 100).round(1)

print("\n🗺️  Market Share by Region:")
for region, share in regional_analysis['market_share'].items():
    print(f"   {region}: {share}%")

# Visualization: Regional Analysis
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

regions = regional_analysis.index
colors_region = ['#264653', '#2A9D8F', '#E9C46A', '#F4A261', '#E76F51']

# Plot 1: Revenue by Region
ax1.bar(regions, regional_analysis['total_revenue'], color=colors_region, 
        edgecolor='black', linewidth=1.5)
ax1.set_ylabel('Total Revenue ($)', fontsize=11, fontweight='bold')
ax1.set_title('Revenue by Region', fontsize=12, fontweight='bold')
ax1.tick_params(axis='x', rotation=45)
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'K'))
ax1.grid(True, alpha=0.3, axis='y')

# Plot 2: Market Share (Pie)
ax2.pie(regional_analysis['market_share'], labels=regions, autopct='%1.1f%%',
        colors=colors_region, startangle=90, textprops={'fontsize': 10, 'fontweight': 'bold'})
ax2.set_title('Market Share by Region', fontsize=12, fontweight='bold')

# Plot 3: Average Order Value
ax3.bar(regions, regional_analysis['avg_order_value'], color=colors_region, 
        edgecolor='black', linewidth=1.5)
ax3.set_ylabel('Avg Order Value ($)', fontsize=11, fontweight='bold')
ax3.set_title('Average Order Value by Region', fontsize=12, fontweight='bold')
ax3.tick_params(axis='x', rotation=45)
ax3.grid(True, alpha=0.3, axis='y')

# Plot 4: Customer Satisfaction
ax4.bar(regions, regional_analysis['avg_rating'], color=colors_region, 
        edgecolor='black', linewidth=1.5)
ax4.set_ylabel('Average Rating (1-5)', fontsize=11, fontweight='bold')
ax4.set_title('Customer Satisfaction by Region', fontsize=12, fontweight='bold')
ax4.tick_params(axis='x', rotation=45)
ax4.set_ylim([3, 5])
ax4.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig(VISUALIZATIONS_DIR / 'regional_analysis.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ Saved: regional_analysis.png")

print("\n" + "=" * 70)
print("ANALYSIS 5: CORRELATION & KEY METRICS")
print("=" * 70)

# Select numeric columns for correlation
numeric_cols = ['quantity', 'unit_price', 'total_revenue', 'discount', 'rating', 'shipping_cost']
correlation_matrix = df[numeric_cols].corr()

print("\n🔗 Correlation Matrix:")
print(correlation_matrix.round(3))

# Find strongest correlations
print("\n💡 Key Correlations (|r| > 0.3):")
for i in range(len(correlation_matrix.columns)):
    for j in range(i+1, len(correlation_matrix.columns)):
        corr_value = correlation_matrix.iloc[i, j]
        if abs(corr_value) > 0.3:
            col1 = correlation_matrix.columns[i]
            col2 = correlation_matrix.columns[j]
            print(f"   {col1} ↔ {col2}: {corr_value:.3f}")

# Visualization: Correlation Heatmap
fig, ax = plt.subplots(figsize=(10, 8))

im = ax.imshow(correlation_matrix, cmap='RdYlGn', aspect='auto', vmin=-1, vmax=1)

# Set ticks and labels
ax.set_xticks(np.arange(len(numeric_cols)))
ax.set_yticks(np.arange(len(numeric_cols)))
ax.set_xticklabels(numeric_cols, rotation=45, ha='right')
ax.set_yticklabels(numeric_cols)

# Add correlation values
for i in range(len(numeric_cols)):
    for j in range(len(numeric_cols)):
        text = ax.text(j, i, f'{correlation_matrix.iloc[i, j]:.2f}',
                      ha='center', va='center', color='black', fontweight='bold')

ax.set_title('Correlation Matrix - Key Metrics', fontsize=14, fontweight='bold', pad=20)
plt.colorbar(im, ax=ax, label='Correlation Coefficient')

plt.tight_layout()
plt.savefig(VISUALIZATIONS_DIR / 'correlation_matrix.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n✅ Saved: correlation_matrix.png")

print("\n" + "=" * 70)
print("KEY BUSINESS INSIGHTS SUMMARY")
print("=" * 70)

print("\n🎯 INSIGHT 1: Revenue Growth Opportunity")
print(f"   • Best month generated ")
print(f"   • Worst month only ")
print(f"   • Gap: ")
print(f"   💡 ACTION: Focus marketing campaigns during low-performing months")

print("\n🎯 INSIGHT 2: Customer Value Hierarchy")
vip_revenue_per_customer = rfm[rfm['customer_type'] == 'VIP']['avg_revenue_per_customer'].values[0]
new_revenue_per_customer = rfm[rfm['customer_type'] == 'New']['avg_revenue_per_customer'].values[0]
print(f"   • VIP customers:  per customer")
print(f"   • New customers:  per customer")
print(f"   • VIP customers are {vip_revenue_per_customer/new_revenue_per_customer:.1f}x more valuable")
print(f"   💡 ACTION: Implement VIP retention program & loyalty incentives")

print("\n🎯 INSIGHT 3: Category Performance")
top_category = category_performance.index[0]
top_category_share = category_performance.loc[top_category, 'revenue_share']
print(f"   • {top_category} dominates with {top_category_share}% revenue share")
print(f"   • Average rating: {category_performance.loc[top_category, 'avg_rating']}/5.0")
print(f"   💡 ACTION: Expand {top_category} inventory & optimize pricing")

print("\n🎯 INSIGHT 4: Regional Market Opportunities")
top_region = regional_analysis.index[0]
bottom_region = regional_analysis.index[-1]
print(f"   • {top_region}:  (leader)")
print(f"   • {bottom_region}:  (untapped)")
print(f"   💡 ACTION: Develop targeted campaigns for {bottom_region} market")

print("\n🎯 INSIGHT 5: Discount Impact")
avg_discount = df['discount'].mean() * 100
discounted_orders = (df['discount'] > 0).sum()
discount_rate = (discounted_orders / len(df)) * 100
print(f"   • {discount_rate:.1f}% of orders use discounts")
print(f"   • Average discount: {avg_discount:.1f}%")
print(f"   💡 ACTION: Test reducing discount depth while increasing frequency")

print("\n" + "=" * 70)
print("✅ PHASE 3 COMPLETE - ANALYSIS & INSIGHTS DONE!")
print("=" * 70)
print(f"\n📊 Generated 5 visualizations in: {VISUALIZATIONS_DIR}")
print("\n💡 NEXT STEP: Phase 4 - Generate Professional PDF Report")
