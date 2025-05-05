import pandas as pd
import sqlite3
import numpy as np

# Connect to SQLite
conn = sqlite3.connect('../keepa_database.db')

# Query for pricing and profitability data
query_pricing = """
SELECT category, asin, title, buy_box_current, buy_box_90_days_avg, 
       fba_pick_pack_fee, referral_fee_current_buy_box, list_price_current,
       used_offer_count_current
FROM keepaproducts
WHERE buy_box_current IS NOT NULL AND buy_box_90_days_avg IS NOT NULL;
"""
pricing_data = pd.read_sql_query(query_pricing, conn)

# 1. Price Stability
pricing_data['price_cv'] = pricing_data.apply(
    lambda row: np.std([row['buy_box_current'], row['buy_box_90_days_avg']]) / 
                np.mean([row['buy_box_current'], row['buy_box_90_days_avg']]) 
                if row['buy_box_90_days_avg'] > 0 else None, axis=1
)
stable_pricing = pricing_data[pricing_data['price_cv'] < 0.1].sort_values('price_cv')
print("Products with Stable Pricing (CV < 0.1):")
print(stable_pricing[['category', 'title', 'buy_box_current', 'price_cv']].head(10))

# 2. Profit Margins
pricing_data['net_profit'] = (
    pricing_data['buy_box_current'] - 
    pricing_data['fba_pick_pack_fee'] - 
    pricing_data['referral_fee_current_buy_box']
)
pricing_data['profit_margin'] = (
    pricing_data['net_profit'] / pricing_data['buy_box_current'] * 100
)
profitable_products = pricing_data[pricing_data['profit_margin'] > 50].sort_values('profit_margin', ascending=False)
print("\nHigh Profit Margin Products (>50%):")
print(profitable_products[['category', 'title', 'buy_box_current', 'net_profit', 'profit_margin']].head(10))

# 3. Price Competitiveness
pricing_data['price_to_list_ratio'] = (
    pricing_data['buy_box_current'] / pricing_data['list_price_current']
)
competitive_pricing = pricing_data[pricing_data['price_to_list_ratio'] < 0.8].sort_values('price_to_list_ratio')
print("\nCompetitively Priced Products (Buy Box < 80% of List Price):")
print(competitive_pricing[['category', 'title', 'buy_box_current', 'list_price_current', 'price_to_list_ratio']].head(10))

# Close connection
conn.close()