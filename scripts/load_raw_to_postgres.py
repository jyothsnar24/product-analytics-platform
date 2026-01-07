import os
import pandas as pd
from sqlalchemy import create_engine, text
from pathlib import Path
import sys

# Add project root to path if needed, though we run from root mostly
DATA_DIR = Path(__file__).parent.parent / "data" / "raw"

# Env vars (should be loaded from .env if running locally, or environment)
POSTGRES_USER = os.getenv("POSTGRES_USER", "admin")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "admin")
POSTGRES_DB = os.getenv("POSTGRES_DB", "analytics")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

DB_URL = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

# Map CSV filenames to table names
FILE_TO_TABLE = {
    "olist_customers_dataset.csv": "raw_customers",
    "olist_geolocation_dataset.csv": "raw_geolocation",
    "olist_order_items_dataset.csv": "raw_order_items",
    "olist_order_payments_dataset.csv": "raw_payments",
    "olist_order_reviews_dataset.csv": "raw_reviews",
    "olist_orders_dataset.csv": "raw_orders",
    "olist_products_dataset.csv": "raw_products",
    "olist_sellers_dataset.csv": "raw_sellers",
    "product_category_name_translation.csv": "raw_product_category_translation"
}

def get_engine():
    try:
        engine = create_engine(DB_URL)
        return engine
    except Exception as e:
        print(f"Failed to create DB engine: {e}")
        sys.exit(1)

def load_file(file_path, table_name, engine):
    print(f"Loading {file_path.name} into {table_name}...")
    try:
        # Load CSV
        df = pd.read_csv(file_path)
        
        # Add _loaded_at for freshness checks
        df['_loaded_at'] = pd.Timestamp.now()
        
        # Write to Postgres
        # 'replace' drops the table if exists. For raw reload this is acceptable in dev/test.
        # chunksize set to avoid memory issues, though Olist is small.
        df.to_sql(
            table_name, 
            engine, 
            if_exists='replace', 
            index=False, 
            chunksize=10000,
            method='multi' 
        )
        print(f"Successfully loaded {len(df)} rows into {table_name}.")
    except Exception as e:
        print(f"Error loading {table_name}: {e}")
        # We don't exit here, attempt other files
        
def main():
    if not DATA_DIR.exists():
        print(f"Data directory not found: {DATA_DIR}")
        sys.exit(1)

    engine = get_engine()
    
    # Test connection
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("Database connection successful.")
    except Exception as e:
        print(f"Database connection failed: {e}")
        sys.exit(1)

    for filename, table_name in FILE_TO_TABLE.items():
        file_path = DATA_DIR / filename
        if file_path.exists():
            load_file(file_path, table_name, engine)
        else:
            print(f"WARNING: File {filename} not found in {DATA_DIR}. Skipping.")

if __name__ == "__main__":
    main()
