import os
import zipfile
import sys
from pathlib import Path

# Try to import kaggle, but don't fail if it's not configured
try:
    import kaggle
except Exception:
    kaggle = None

DATA_DIR = Path(__file__).parent.parent / "data" / "raw"
DATASET_NAME = "olistbr/brazilian-ecommerce"

REQUIRED_FILES = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv"
]

def check_existing_files():
    """Check if all required files exist."""
    missing = []
    for f in REQUIRED_FILES:
        if not (DATA_DIR / f).exists():
            missing.append(f)
    return missing

def download_manual_instructions():
    print("\n" + "!" * 80)
    print("MANUAL DOWNLOAD REQUIRED (Kaggle API not configured or failed)")
    print("!" * 80)
    print(f"\n1. Go to: https://www.kaggle.com/datasets/{DATASET_NAME}")
    print("2. Download the dataset (zip file).")
    print(f"3. Extract all CSV files into: {DATA_DIR.absolute()}")
    print("4. Ensure the file names match exactly what is expected.")
    print("\nExpected files:")
    for f in REQUIRED_FILES:
        print(f" - {f}")
    print("\n" + "!" * 80 + "\n")

def download_via_kaggle():
    """Attempt to download via Kaggle API."""
    if not kaggle:
        print("Kaggle library not installed or configuration invalid.")
        return False
    
    print(f"Attempting download via Kaggle API: {DATASET_NAME}...")
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
        
        # Download to data/raw
        api.dataset_download_files(DATASET_NAME, path=DATA_DIR, unzip=True)
        print("Download and extraction complete.")
        return True
    except Exception as e:
        print(f"Kaggle download failed: {e}")
        return False

def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    missing = check_existing_files()
    if not missing:
        print("All required files are present. Skipping download.")
        return

    print(f"Missing {len(missing)} files. Attempting to acquire data...")
    
    # Try Kaggle first
    success = download_via_kaggle()
    
    if success:
        missing_after = check_existing_files()
        if not missing_after:
            print("Successfully acquired all files.")
        else:
            print(f"Download finished but files are still missing: {missing_after}")
            download_manual_instructions()
    else:
        download_manual_instructions()
        sys.exit(1)

if __name__ == "__main__":
    main()
