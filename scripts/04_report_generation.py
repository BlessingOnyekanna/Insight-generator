"""
INSIGHT GENERATOR - Phase 4: PDF Report (FINAL WORKING VERSION)
Portfolio Project by Queen Onyekanna
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime
import pandas as pd
from config import CLEANED_DATA_PATH, PDF_REPORT_PATH, VISUALIZATIONS_DIR

# WORKING currency formatter
def fmt_currency(value):
    value = round(float(value), 2)
    dollars = int(value)
    cents = int(round((value - dollars) * 100))
    s = str(dollars)
    
    # Insert commas by slicing
    if len(s) <= 3:
        formatted = s
    elif len(s) <= 6:
        formatted = s[:-3] + ',' + s[-3:]
    elif len(s) <= 9:
        formatted = s[:-6] + ',' + s[-6:-3] + ',' + s[-3:]
    else:
        formatted = s[:-9] + ',' + s[-9:-6] + ',' + s[-6:-3] + ',' + s[-3:]
    
    return '$' + formatted + '.' + f'{cents:02d}'

def fmt_percent(value):
    return f'{float(value):+.1f}%'

print("=" * 70)
print("PHASE 4: GENERATING PDF REPORT (FINAL)")
print("=" * 70)

# Load data
print("\n📂 Loading data...")
df = pd.read_csv(CLEANED_DATA_PATH)
df['order_date'] = pd.to_datetime(df['order_date'])
print(f"✅ Loaded {len(df)} records")

# Calculate metrics
total_revenue = df['total_revenue'].sum()
avg_order_value = df['total_revenue'].mean()
total_orders = len(df)
avg_rating = df['rating'].mean()
total_categories = df['category'].nunique()
total_regions = df['region'].nunique()

# Format values
total_revenue_str = fmt_currency(total_revenue)
avg_order_value_str = fmt_currency(avg_order_value)

print(f"\n📊 Key Metrics:")
print(f"   Total Revenue: {total_revenue_str}")
print(f"   Avg Order: {avg_order_value_str}")

# Create PDF
doc = SimpleDocTemplate(str(PDF_REPORT_PATH), pagesize=letter,
                       rightMargin=72, leftMargin=72,
                       topMargin=72, bottomMargin=18)

elements = []
styles = getSampleStyleSheet()

# Styles
title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'],
    fontSize=24, textColor=colors.HexColor('#1a1a1a'),
    spaceAfter=30, alignment=TA_CENTER, fontName='Helvetica-Bold')

heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading2'],
    fontSize=16, textColor=colors.HexColor('#2E86AB'),
    spaceAfter=12, spaceBefore=12, fontName='Helvetica-Bold')

subheading_style = ParagraphStyle('CustomSubHeading', parent=styles['Heading3'],
    fontSize=14, textColor=colors.HexColor('#444444'),
    spaceAfter=10, fontName='Helvetica-Bold')

body_style = ParagraphStyle('CustomBody', parent=styles['BodyText'],
    fontSize=11, textColor=colors.HexColor('#333333'),
    spaceAfter=12, alignment=TA_JUSTIFY, leading=14)

centered_style = ParagraphStyle('Centered', parent=body_style, alignment=TA_CENTER)

print("\n📝 Building report...")

# COVER PAGE
elements.append(Spacer(1, 2*inch))
elements.append(Paragraph("<b>E-COMMERCE SALES ANALYTICS</b>", title_style))
elements.append(Spacer(1, 0.3*inch))
elements.append(Paragraph("<b>Comprehensive Business Insights Report</b>", heading_style))
elements.append(Spacer(1, 1*inch))

report_date = datetime.now().strftime("%B %d, %Y")
metadata_text = f"""<b>Report Generated:</b> {report_date}<br/>
<b>Analysis Period:</b> {df['order_date'].min().strftime('%B %Y')} - {df['order_date'].max().strftime('%B %Y')}<br/>
<b>Total Transactions:</b> {total_orders}<br/>
<b>Total Revenue:</b> {total_revenue_str}"""

elements.append(Paragraph(metadata_text, centered_style))
elements.append(Spacer(1, 1*inch))
elements.append(Paragraph("<i>Prepared by: Queen Onyekanna<br/>Insight Generator - Advanced Analytics Portfolio Project</i>", centered_style))
elements.append(PageBreak())

# EXECUTIVE DASHBOARD
elements.append(Paragraph("<b>EXECUTIVE DASHBOARD</b>", heading_style))
elements.append(Spacer(1, 0.3*inch))

# Calculate metrics
monthly_revenue = df.groupby(df['order_date'].dt.to_period('M')).agg({
    'total_revenue': 'sum', 'order_id': 'count'
}).reset_index()
monthly_revenue.columns = ['month', 'revenue', 'orders']

revenue_growth = ((monthly_revenue['revenue'].iloc[-1] - monthly_revenue['revenue'].iloc[0]) / 
                  monthly_revenue['revenue'].iloc[0] * 100)

customer_stats = df.groupby('customer_type').agg({
    'total_revenue': 'sum', 'order_id': 'count'
})
returning_revenue_pct = (customer_stats.loc['Returning', 'total_revenue'] / total_revenue * 100)

revenue_growth_str = fmt_percent(revenue_growth)

# KPI Table
kpi_data = [
    ['KEY PERFORMANCE INDICATORS', ''],
    ['', ''],
    ['Total Revenue', total_revenue_str],
    ['Average Order Value', avg_order_value_str],
    ['Total Orders', str(total_orders)],
    ['Customer Satisfaction', f'{avg_rating:.2f} / 5.0'],
    ['Revenue Growth', revenue_growth_str],
    ['Returning Customer Revenue', f'{returning_revenue_pct:.1f}%'],
]

kpi_table = Table(kpi_data, colWidths=[3.5*inch, 2.5*inch])
kpi_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E86AB')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 14),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ('BACKGROUND', (0, 2), (-1, -1), colors.beige),
    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ('FONTNAME', (0, 2), (0, -1), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 2), (-1, -1), 11),
    ('ROWBACKGROUNDS', (0, 2), (-1, -1), [colors.white, colors.lightgrey]),
    ('PADDING', (0, 0), (-1, -1), 8),
]))

elements.append(kpi_table)
elements.append(Spacer(1, 0.3*inch))

# Top 3 Insights
category_stats = df.groupby('category')['total_revenue'].sum().sort_values(ascending=False)
top_category = category_stats.index[0]
top_category_pct = (category_stats.iloc[0] / total_revenue * 100)

elements.append(Paragraph('<b><font color="#2E86AB" size="12">TOP 3 BUSINESS OPPORTUNITIES</font></b>', centered_style))
elements.append(Spacer(1, 0.1*inch))

insights_text = f"""<b>1. Revenue Seasonality:</b> {revenue_growth_str} growth opportunity through targeted campaigns<br/><br/>
<b>2. Customer Retention:</b> Returning customers generate {returning_revenue_pct:.1f}% of revenue<br/><br/>
<b>3. Category Focus:</b> {top_category} drives {top_category_pct:.1f}% of revenue"""

elements.append(Paragraph(insights_text, body_style))
elements.append(Spacer(1, 0.3*inch))

# Quick Actions
elements.append(Paragraph('<b><font color="#C73E1D" size="12">3 ACTIONS TO TAKE THIS WEEK</font></b>', centered_style))
elements.append(Spacer(1, 0.1*inch))

actions_text = """<b>Action 1:</b> Launch VIP email campaign with 10% loyalty discount<br/><br/>
<b>Action 2:</b> Schedule promotional campaign for low-performing months<br/><br/>
<b>Action 3:</b> Review Books category profitability"""

elements.append(Paragraph(actions_text, body_style))
elements.append(PageBreak())

# EXECUTIVE SUMMARY
elements.append(Paragraph("<b>EXECUTIVE SUMMARY</b>", heading_style))
elements.append(Spacer(1, 0.2*inch))

exec_summary = f"""This report analyzes {len(df['order_date'].dt.to_period('M').unique())} months of e-commerce data, 
revealing insights into revenue trends, customer behavior, and market dynamics.<br/><br/>
<b>Key Highlights:</b><br/>
- Total revenue: <b>{total_revenue_str}</b><br/>
- Average order value: <b>{avg_order_value_str}</b><br/>
- Customer satisfaction: <b>{avg_rating:.2f}/5.0 stars</b><br/>
- Total orders: <b>{total_orders}</b><br/>
- Product categories: <b>{total_categories}</b><br/>
- Geographic coverage: <b>{total_regions} regions</b><br/><br/>
<b>Revenue Trend:</b> Business shows <b>{revenue_growth_str}</b> growth with strong seasonal patterns."""

elements.append(Paragraph(exec_summary, body_style))
elements.append(PageBreak())

# INSIGHT 1
elements.append(Paragraph("<b>INSIGHT 1: REVENUE TRENDS & SEASONALITY</b>", heading_style))
elements.append(Spacer(1, 0.2*inch))

best_month = monthly_revenue.loc[monthly_revenue['revenue'].idxmax()]
worst_month = monthly_revenue.loc[monthly_revenue['revenue'].idxmin()]
avg_monthly = monthly_revenue['revenue'].mean()

best_month_rev = fmt_currency(best_month['revenue'])
worst_month_rev = fmt_currency(worst_month['revenue'])
revenue_gap = fmt_currency(best_month['revenue'] - worst_month['revenue'])
avg_monthly_str = fmt_currency(avg_monthly)
expected_impact = fmt_currency(worst_month['revenue'] * 0.175)

insight1 = f"""<b>Finding:</b> Revenue shows significant monthly variation with strong seasonal patterns.<br/><br/>
<b>Key Metrics:</b><br/>
- Best month: <b>{best_month['month']}</b> with <b>{best_month_rev}</b> ({int(best_month['orders'])} orders)<br/>
- Lowest month: <b>{worst_month['month']}</b> with <b>{worst_month_rev}</b> ({int(worst_month['orders'])} orders)<br/>
- Revenue gap: <b>{revenue_gap}</b><br/>
- Average monthly revenue: <b>{avg_monthly_str}</b><br/><br/>
<b>Business Implication:</b> The {(best_month['revenue'] / worst_month['revenue']):.1f}x difference presents 
significant opportunity for revenue optimization.<br/><br/>
<b>Recommendation:</b> Implement promotional campaigns 2-3 weeks before historically slow months.<br/><br/>
<b>Expected Impact:</b> 15-20% revenue increase in low months = <b>{expected_impact}</b> additional monthly revenue"""

elements.append(Paragraph(insight1, body_style))
elements.append(Spacer(1, 0.2*inch))

if (VISUALIZATIONS_DIR / 'revenue_trends.png').exists():
    img = Image(str(VISUALIZATIONS_DIR / 'revenue_trends.png'), width=6*inch, height=4*inch)
    elements.append(img)

elements.append(PageBreak())

# INSIGHT 2
elements.append(Paragraph("<b>INSIGHT 2: CUSTOMER VALUE HIERARCHY</b>", heading_style))
elements.append(Spacer(1, 0.2*inch))

customer_stats_full = df.groupby('customer_type').agg({
    'total_revenue': ['sum', 'mean', 'count']
})
customer_stats_full.columns = ['total_revenue', 'avg_order_value', 'order_count']
customer_stats_full = customer_stats_full.sort_values('total_revenue', ascending=False)

insight2 = """<b>Finding:</b> Customer segments show dramatically different value profiles.<br/><br/><b>Segment Performance:</b><br/>"""

for customer_type in customer_stats_full.index:
    revenue = customer_stats_full.loc[customer_type, 'total_revenue']
    avg_value = customer_stats_full.loc[customer_type, 'avg_order_value']
    count = int(customer_stats_full.loc[customer_type, 'order_count'])
    revenue_share = (revenue / total_revenue * 100)
    
    revenue_str = fmt_currency(revenue)
    avg_value_str = fmt_currency(avg_value)
    
    insight2 += f"• <b>{customer_type}:</b> {revenue_str} ({revenue_share:.1f}%) | {count} orders | {avg_value_str} avg<br/>"

returning_pct = (customer_stats_full.loc['Returning', 'total_revenue'] / total_revenue * 100)
retention_impact = fmt_currency(total_revenue * 0.20)

insight2 += f"""<br/><b>Business Implication:</b> Returning customers generate {returning_pct:.1f}% of revenue.<br/><br/>
<b>Recommendation:</b> Develop VIP loyalty program with exclusive benefits.<br/><br/>
<b>Expected Impact:</b> 15-25% revenue increase = <b>{retention_impact}</b> additional annual revenue"""

elements.append(Paragraph(insight2, body_style))
elements.append(Spacer(1, 0.2*inch))

if (VISUALIZATIONS_DIR / 'customer_segments.png').exists():
    img = Image(str(VISUALIZATIONS_DIR / 'customer_segments.png'), width=6*inch, height=4*inch)
    elements.append(img)

elements.append(PageBreak())

# INSIGHT 3
elements.append(Paragraph("<b>INSIGHT 3: PRODUCT CATEGORY PERFORMANCE</b>", heading_style))
elements.append(Spacer(1, 0.2*inch))

category_perf = df.groupby('category').agg({
    'total_revenue': 'sum',
    'order_id': 'count',
    'rating': 'mean'
})
category_perf.columns = ['revenue', 'orders', 'rating']
category_perf = category_perf.sort_values('revenue', ascending=False)
category_perf['revenue_share'] = (category_perf['revenue'] / category_perf['revenue'].sum() * 100)

top_cat = category_perf.index[0]
bottom_cat = category_perf.index[-1]

insight3 = """<b>Finding:</b> Product categories show highly uneven performance distribution.<br/><br/><b>Category Breakdown:</b><br/>"""

for cat in category_perf.index:
    revenue = category_perf.loc[cat, 'revenue']
    share = category_perf.loc[cat, 'revenue_share']
    rating = category_perf.loc[cat, 'rating']
    orders = int(category_perf.loc[cat, 'orders'])
    
    revenue_str = fmt_currency(revenue)
    insight3 += f"• <b>{cat}:</b> {revenue_str} ({share:.1f}%) | {orders} orders | {rating:.2f}★<br/>"

top_share = category_perf.loc[top_cat, 'revenue_share']
bottom_share = category_perf.loc[bottom_cat, 'revenue_share']
category_impact = fmt_currency(category_perf.loc[top_cat, 'revenue'] * 0.125)

insight3 += f"""<br/><b>Business Implication:</b> {top_cat} generates {top_share:.1f}% of revenue but presents concentration risk. 
{bottom_cat} underperforms ({bottom_share:.1f}%).<br/><br/>
<b>Recommendation:</b> Expand {top_cat} inventory and diversify portfolio.<br/><br/>
<b>Expected Impact:</b> 10-15% growth in top category = <b>{category_impact}</b> additional revenue"""

elements.append(Paragraph(insight3, body_style))
elements.append(Spacer(1, 0.2*inch))

if (VISUALIZATIONS_DIR / 'category_performance.png').exists():
    img = Image(str(VISUALIZATIONS_DIR / 'category_performance.png'), width=6*inch, height=3.5*inch)
    elements.append(img)

elements.append(PageBreak())

# INSIGHT 4
elements.append(Paragraph("<b>INSIGHT 4: REGIONAL MARKET OPPORTUNITIES</b>", heading_style))
elements.append(Spacer(1, 0.2*inch))

regional_perf = df.groupby('region').agg({
    'total_revenue': 'sum',
    'order_id': 'count',
    'rating': 'mean'
})
regional_perf.columns = ['revenue', 'orders', 'rating']
regional_perf = regional_perf.sort_values('revenue', ascending=False)
regional_perf['market_share'] = (regional_perf['revenue'] / regional_perf['revenue'].sum() * 100)

top_region = regional_perf.index[0]
growth_region = regional_perf.index[-1]

insight4 = """<b>Finding:</b> Regional performance varies significantly with untapped growth opportunities.<br/><br/><b>Regional Performance:</b><br/>"""

for region in regional_perf.index:
    revenue = regional_perf.loc[region, 'revenue']
    share = regional_perf.loc[region, 'market_share']
    rating = regional_perf.loc[region, 'rating']
    orders = int(regional_perf.loc[region, 'orders'])
    
    revenue_str = fmt_currency(revenue)
    insight4 += f"• <b>{region}:</b> {revenue_str} ({share:.1f}%) | {orders} orders | {rating:.2f}★<br/>"

top_share = regional_perf.loc[top_region, 'market_share']
growth_share = regional_perf.loc[growth_region, 'market_share']
growth_revenue = regional_perf.loc[growth_region, 'revenue']
regional_impact = fmt_currency(growth_revenue * 0.50)

insight4 += f"""<br/><b>Business Implication:</b> {top_region} leads with {top_share:.1f}% market share. 
{growth_region} represents untapped opportunity ({growth_share:.1f}%).<br/><br/>
<b>Recommendation:</b> Launch targeted expansion in {growth_region} with localized marketing.<br/><br/>
<b>Expected Impact:</b> 40-60% increase in {growth_region} = <b>{regional_impact}</b> within 12 months"""

elements.append(Paragraph(insight4, body_style))
elements.append(Spacer(1, 0.2*inch))

if (VISUALIZATIONS_DIR / 'regional_analysis.png').exists():
    img = Image(str(VISUALIZATIONS_DIR / 'regional_analysis.png'), width=6*inch, height=4*inch)
    elements.append(img)

elements.append(PageBreak())

# INSIGHT 5
elements.append(Paragraph("<b>INSIGHT 5: PRICING & DISCOUNT OPTIMIZATION</b>", heading_style))
elements.append(Spacer(1, 0.2*inch))

discounted_orders = (df['discount'] > 0).sum()
discount_rate = (discounted_orders / len(df) * 100)
avg_discount_pct = (df['discount'].mean() * 100)
revenue_with_discount = df[df['discount'] > 0]['total_revenue'].sum()
revenue_without_discount = df[df['discount'] == 0]['total_revenue'].sum()

revenue_with_disc_str = fmt_currency(revenue_with_discount)
revenue_without_disc_str = fmt_currency(revenue_without_discount)
margin_improvement = fmt_currency(total_revenue * 0.10)

insight5 = f"""<b>Finding:</b> Current discount strategy has optimization potential.<br/><br/>
<b>Discount Metrics:</b><br/>
- Orders with discounts: <b>{discounted_orders}</b> ({discount_rate:.1f}%)<br/>
- Orders without discounts: <b>{len(df) - discounted_orders}</b> ({100 - discount_rate:.1f}%)<br/>
- Average discount: <b>{avg_discount_pct:.2f}%</b><br/>
- Revenue from discounted orders: <b>{revenue_with_disc_str}</b><br/>
- Revenue from full-price orders: <b>{revenue_without_disc_str}</b><br/><br/>
<b>Business Implication:</b> {100 - discount_rate:.1f}% purchase at full price, suggesting potential over-discounting.<br/><br/>
<b>Recommendation:</b> Implement dynamic pricing with A/B testing and segment-based discounting.<br/><br/>
<b>Expected Impact:</b> 8-12% margin improvement = <b>{margin_improvement}</b> additional profit"""

elements.append(Paragraph(insight5, body_style))
elements.append(Spacer(1, 0.2*inch))

if (VISUALIZATIONS_DIR / 'correlation_matrix.png').exists():
    elements.append(Paragraph("<b>Key Metric Correlations:</b>", subheading_style))
    img = Image(str(VISUALIZATIONS_DIR / 'correlation_matrix.png'), width=5*inch, height=4*inch)
    elements.append(img)

elements.append(PageBreak())

# ACTION PLAN
elements.append(Paragraph("<b>STRATEGIC ACTION PLAN</b>", heading_style))
elements.append(Spacer(1, 0.2*inch))

total_opportunity = (worst_month['revenue'] * 0.175) + (total_revenue * 0.20) + \
                   (category_perf.loc[top_cat, 'revenue'] * 0.125) + \
                   (growth_revenue * 0.50) + (total_revenue * 0.10)
total_opportunity_str = fmt_currency(total_opportunity)

action_plan = f"""<b>Immediate Actions (0-30 days):</b><br/>
1. Launch VIP customer retention program<br/>
2. Implement A/B testing on discount strategies<br/>
3. Analyze underperforming category profitability<br/>
4. Set up automated revenue tracking<br/><br/>
<b>Short-term Initiatives (1-3 months):</b><br/>
1. Develop targeted campaigns for low-performing months<br/>
2. Expand inventory in top categories<br/>
3. Test regional-specific promotions<br/>
4. Optimize pricing by customer segment<br/><br/>
<b>Long-term Strategy (3-12 months):</b><br/>
1. Full market expansion in underserved regions<br/>
2. Portfolio diversification to reduce risk<br/>
3. Build predictive demand models<br/>
4. Implement customer lifetime value tracking<br/><br/>
<b>Expected Financial Impact:</b><br/>
- Revenue increase: 15-25% year-over-year<br/>
- Margin improvement: 8-12%<br/>
- Customer retention: 10-15% increase<br/>
- Regional expansion ROI: 40-60%<br/><br/>
<b>Total Revenue Opportunity: {total_opportunity_str}</b>"""

elements.append(Paragraph(action_plan, body_style))
elements.append(Spacer(1, 0.3*inch))

# CONCLUSION
elements.append(Paragraph("<b>CONCLUSION</b>", heading_style))
elements.append(Spacer(1, 0.2*inch))

conclusion = f"""This analysis of {total_orders} e-commerce transactions reveals significant growth opportunities. 
The data demonstrates clear patterns in customer behavior, product performance, and regional dynamics.<br/><br/>
<b>Key Takeaways:</b><br/>
- Revenue concentration presents both strength and risk<br/>
- Customer segmentation shows clear value hierarchy<br/>
- Seasonal patterns offer predictable opportunities<br/>
- Discount strategy has margin improvement potential<br/>
- Emerging markets show strong expansion potential<br/><br/>
By implementing recommended actions, expect substantial improvements in revenue, profitability, and customer lifetime value. 
Total identified opportunities: <b>{total_opportunity_str}</b>.<br/><br/>
Regular monitoring and iterative optimization will be essential to sustaining competitive advantage.<br/><br/>
<i>Generated using advanced analytics: statistical analysis, customer segmentation (RFM), correlation analysis, 
and data visualization best practices.</i>"""

elements.append(Paragraph(conclusion, body_style))

# BUILD PDF
print("\n📄 Building PDF...")
doc.build(elements)

print(f"\n✅ PDF Generated Successfully!")
print(f"📁 {PDF_REPORT_PATH}")
print(f"\n🎉 ALL NUMBERS DISPLAYING:")
print(f"   • Total Revenue: {total_revenue_str}")
print(f"   • Avg Order: {avg_order_value_str}")
print(f"   • Total Opportunity: {total_opportunity_str}")
print("\n💼 OPEN THE PDF NOW TO VERIFY!")
