import pandas as pd
import sqlite3
import os
from pathlib import Path

# List of CSV files
csv_files = [
    "appliances.csv", "babyproducts.csv", "beauty-and-personalcare.csv",
    "books.csv", "cell-phones-accessories.csv", "clothing-shoes-jewelry.csv",
    "electronics.csv", "home-and-kitchen.csv", "office-products.csv",
    "pet-supplies.csv", "toys-and-games.csv"
]

# Directory where CSV files are stored (update this path)
data_dir = Path("./rawdata/")

# SQLite database connection
db_path = "./keepa_database.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create table in SQLite if it doesn't exist
create_table_query = """
CREATE TABLE IF NOT EXISTS keepaproducts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    locale TEXT,
    category TEXT,
    asin TEXT,
    title TEXT,
    image TEXT,
    sales_rank_current INTEGER,
    sales_rank_90_days_avg FLOAT,
    sales_rank_drops_last_90_days INTEGER,
    bought_in_past_month INTEGER,
    ninety_days_change_percent_monthly_sold FLOAT,
    return_rate TEXT,
    reviews_rating FLOAT,
    reviews_count INTEGER,
    buy_box_current FLOAT,
    buy_box_90_days_avg FLOAT,
    buy_box_stock INTEGER,
    buy_box_90_days_oos FLOAT,
    buy_box_seller TEXT,
    buy_box_is_fba TEXT,
    fba_pick_pack_fee FLOAT,
    referral_fee_percent FLOAT,
    referral_fee_current_buy_box FLOAT,
    list_price_current FLOAT,
    total_offer_count INTEGER,
    new_offer_count_current INTEGER,
    used_offer_count_current INTEGER,
    videos_count INTEGER,
    has_a_plus_content TEXT
);
"""
cursor.execute(create_table_query)
conn.commit()

# Function to clean and convert price columns
def clean_price(price):
    if isinstance(price, str):
        price = price.replace('$', '').strip()
        try:
            return float(price)
        except ValueError:
            return None
    return float(price) if price else None

# Function to safely convert percentage strings to float
def safe_percentage_convert(value):
    if pd.isna(value):
        return None
    if isinstance(value, str):
        value = value.replace('%', '').strip()
        if value == '-' or value == '':
            return None
        try:
            return float(value)
        except ValueError:
            return None
    return float(value) if value else None

# Load CSVs and insert into SQLite
for csv_file in csv_files:
    file_path = data_dir / csv_file
    if not file_path.exists():
        print(f"File {csv_file} not found, skipping...")
        continue
    
    # Read CSV
    df = pd.read_csv(file_path)
    
    # Add category column based on file name
    category = csv_file.replace('.csv', '').replace('-', ' ').title()
    df['category'] = category
    
    # Rename columns to match expected lowercase format
    column_mapping = {
        'Locale': 'locale',
        'Image': 'image',
        'ASIN': 'asin',
        'Title': 'title',
        'Sales Rank: Current': 'sales_rank_current',
        'Sales Rank: 90 days avg.': 'sales_rank_90_days_avg',
        'Sales Rank: Drops last 90 days': 'sales_rank_drops_last_90_days',
        'Bought in past month': 'bought_in_past_month',
        '90 days change % monthly sold': 'ninety_days_change_percent_monthly_sold',
        'Return Rate': 'return_rate',
        'Reviews: Rating': 'reviews_rating',
        'Reviews: Review Count': 'reviews_count',
        'Buy Box 🚚: Current': 'buy_box_current',
        'Buy Box 🚚: 90 days avg.': 'buy_box_90_days_avg',
        'Buy Box 🚚: Stock': 'buy_box_stock',
        'Buy Box 🚚: 90 days OOS': 'buy_box_90_days_oos',
        'Buy Box Seller': 'buy_box_seller',
        'Buy Box: Is FBA': 'buy_box_is_fba',
        'FBA Pick&Pack Fee': 'fba_pick_pack_fee',
        'Referral Fee %': 'referral_fee_percent',
        'Referral Fee based on current Buy Box price': 'referral_fee_current_buy_box',
        'List Price: Current': 'list_price_current',
        'Total Offer Count': 'total_offer_count',
        'New Offer Count: Current': 'new_offer_count_current',
        'Used Offer Count: Current': 'used_offer_count_current',
        'Videos: Video Count': 'videos_count',
        'A+ Content: Has A+ Content': 'has_a_plus_content'
    }
    
    # Rename columns that exist in the dataframe
    rename_dict = {k: v for k, v in column_mapping.items() if k in df.columns}
    df = df.rename(columns=rename_dict)
    
    # Clean price columns
    price_columns = ['buy_box_current', 'buy_box_90_days_avg', 'list_price_current', 
                     'fba_pick_pack_fee', 'referral_fee_current_buy_box']
    for col in price_columns:
        if col in df.columns:
            df[col] = df[col].apply(clean_price)
    
    # Convert percentage columns safely
    if 'ninety_days_change_percent_monthly_sold' in df.columns:
        df['ninety_days_change_percent_monthly_sold'] = df['ninety_days_change_percent_monthly_sold'].apply(safe_percentage_convert)
    if 'buy_box_90_days_oos' in df.columns:
        df['buy_box_90_days_oos'] = df['buy_box_90_days_oos'].apply(safe_percentage_convert)
    if 'referral_fee_percent' in df.columns:
        df['referral_fee_percent'] = df['referral_fee_percent'].apply(safe_percentage_convert)
    
    # Select columns for SQLite (only those that exist in the dataframe)
    columns_to_store = [
        'locale', 'category', 'asin', 'title', 'image', 'sales_rank_current', 'sales_rank_90_days_avg',
        'sales_rank_drops_last_90_days', 'bought_in_past_month', 'ninety_days_change_percent_monthly_sold',
        'return_rate', 'reviews_rating', 'reviews_count', 'buy_box_current',
        'buy_box_90_days_avg', 'buy_box_stock', 'buy_box_90_days_oos',
        'buy_box_seller', 'buy_box_is_fba', 'fba_pick_pack_fee', 'referral_fee_percent',
        'referral_fee_current_buy_box', 'list_price_current',
        'total_offer_count', 'new_offer_count_current', 'used_offer_count_current',
        'videos_count', 'has_a_plus_content'
    ]
    
    # Filter to only include columns that exist in the dataframe
    available_columns = [col for col in columns_to_store if col in df.columns]
    df_subset = df[available_columns].copy()
    
    # Insert data into SQLite
    df_subset.to_sql('keepaproducts', conn, if_exists='append', index=False)
    print(f"Inserted {len(df_subset)} records from {csv_file} into SQLite.")

# Commit and close connection
conn.commit()
conn.close()