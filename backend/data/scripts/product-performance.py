import pandas as pd
import sqlite3

# Connect to SQLite
conn = sqlite3.connect('../keepa_database.db')

# 1. Top-Performing Products
query_top_products = """
SELECT category, asin, title, sales_rank_current, bought_in_past_month, reviews_rating, reviews_count
FROM keepaproducts
WHERE sales_rank_current <= 100 AND bought_in_past_month >= 1000
ORDER BY sales_rank_current ASC
LIMIT 20;
"""
top_products = pd.read_sql_query(query_top_products, conn)
print("Top-Performing Products:")
print(top_products[['category', 'title', 'sales_rank_current', 'bought_in_past_month']])

# 2. Category Trends
query_category_trends = """
SELECT category, 
       AVG(sales_rank_current) as avg_sales_rank, 
       SUM(bought_in_past_month) as total_units_sold,
       COUNT(*) as product_count
FROM keepaproducts
WHERE sales_rank_current IS NOT NULL
GROUP BY category
ORDER BY avg_sales_rank ASC;
"""
category_trends = pd.read_sql_query(query_category_trends, conn)
print("\nCategory Trends:")
print(category_trends)

# 3. Review Impact
query_review_impact = """
SELECT sales_rank_current, reviews_rating, reviews_count
FROM keepaproducts
WHERE sales_rank_current IS NOT NULL AND reviews_count > 0;
"""
review_data = pd.read_sql_query(query_review_impact, conn)

# Correlation between reviews and sales rank
correlation_rating = review_data['sales_rank_current'].corr(review_data['reviews_rating'])
correlation_count = review_data['sales_rank_current'].corr(review_data['reviews_count'])
print(f"\nCorrelation between Sales Rank and Review Rating: {correlation_rating:.2f}")
print(f"Correlation between Sales Rank and Review Count: {correlation_count:.2f}")

# Close connection
conn.close()