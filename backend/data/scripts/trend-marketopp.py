import pandas as pd
import sqlite3
from collections import Counter

# Connect to SQLite
conn = sqlite3.connect('../keepa_database.db')

# 1. Emerging Trends
query_trends = """
SELECT category, asin, title, sales_rank_current, 
       ninety_days_change_percent_monthly_sold, bought_in_past_month
FROM keepaproducts
WHERE ninety_days_change_percent_monthly_sold > 50
ORDER BY ninety_days_change_percent_monthly_sold DESC;
"""
emerging_trends = pd.read_sql_query(query_trends, conn)
print("Emerging Trends (Sales Growth > 50%):")
print(emerging_trends[['category', 'title', 'sales_rank_current', 'ninety_days_change_percent_monthly_sold']].head(10))

# 2. Niche Opportunities
query_niche = """
SELECT category, 
       AVG(sales_rank_current) as avg_sales_rank, 
       AVG(total_offer_count) as avg_offer_count,
       SUM(bought_in_past_month) as total_units_sold
FROM keepaproducts
WHERE sales_rank_current IS NOT NULL
GROUP BY category
HAVING avg_offer_count < 5 AND total_units_sold > 1000
ORDER BY avg_sales_rank ASC;
"""
niche_opportunities = pd.read_sql_query(query_niche, conn)
print("\nNiche Opportunities (Low Competition, High Demand):")
print(niche_opportunities)

# 3. Consumer Preferences (Color Analysis)
query_attributes = """
SELECT category, "Variation Attributes"
FROM keepaproducts
WHERE "Variation Attributes" IS NOT NULL;
"""
attributes_data = pd.read_sql_query(query_attributes, conn)

# Extract colors from Variation Attributes
colors = []
for attrs in attributes_data['Variation Attributes']:
    if 'Color' in attrs:
        color = attrs.split('Color: ')[-1].split(';')[0].strip()
        colors.append(color)

color_counts = Counter(colors)
top_colors = pd.DataFrame(color_counts.items(), columns=['Color', 'Count']).sort_values('Count', ascending=False)
print("\nTop Consumer Preferred Colors:")
print(top_colors.head(10))

# Close connection
conn.close()