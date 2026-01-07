from dagster import asset, AssetExecutionContext
import sys
import os
import subprocess

# We need to add the scripts folder to the path to import them, 
# or just run them purely as subprocesses to avoid import side-effects.
# Subprocess is safer for "scripts".

SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "scripts")

@asset(group_name="ingestion", description="Downloads Olist dataset from Kaggle or verifies manual presence.")
def raw_data_files(context: AssetExecutionContext):
    script_path = os.path.join(SCRIPTS_DIR, "download_olist.py")
    result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
    
    if result.returncode != 0:
        raise Exception(f"Download script failed: {result.stdout} \n {result.stderr}")
    
    context.log.info(result.stdout)
    return "Data Files Present"

@asset(group_name="ingestion", deps=[raw_data_files], description="Loads raw CSVs into Postgres.")
def raw_tables(context: AssetExecutionContext):
    script_path = os.path.join(SCRIPTS_DIR, "load_raw_to_postgres.py")
    result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
    
    if result.returncode != 0:
        raise Exception(f"Load script failed: {result.stdout} \n {result.stderr}")
    
    context.log.info(result.stdout)
    return "Raw Tables Loaded"
