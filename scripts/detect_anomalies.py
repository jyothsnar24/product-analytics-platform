import os
import sys
import pandas as pd
from sqlalchemy import create_engine

# Configuration
DB_USER = os.getenv('POSTGRES_USER', 'admin')
DB_PASS = os.getenv('POSTGRES_PASSWORD', 'admin')
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_PORT = os.getenv('POSTGRES_PORT', '5432')
DB_NAME = os.getenv('POSTGRES_DB', 'analytics')

# Check if we are running in a CI/CD or Alerting environment (Optional)
WEBHOOK_URL = os.getenv('ALERT_WEBHOOK_URL', '') 

CONN_STR = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

def get_data():
    """Fetch daily Gross Revenue from the KPI mart."""
    print("Fetching data from public.mart_kpis_daily...")
    engine = create_engine(CONN_STR)
    query = """
    SELECT metric_date, gross_revenue 
    FROM public.mart_kpis_daily 
    ORDER BY metric_date ASC
    """
    try:
        df = pd.read_sql(query, engine, parse_dates=['metric_date'])
        return df
    except Exception as e:
        print(f"Error fetching data: {e}")
        sys.exit(1)

def detect_anomalies(df):
    """
    Calculate rolling Z-Score for Gross Revenue.
    Anomaly = |Z-Score| > 2.5 (Adjust threshold as needed)
    """
    if df.empty:
        return pd.DataFrame()

    window_size = 7 # Weekly rolling window
    threshold = 2.0 # Lower threshold for the sake of demonstration with sparse data

    # Calculate rolling stats
    df['rolling_mean'] = df['gross_revenue'].rolling(window=window_size).mean()
    df['rolling_std'] = df['gross_revenue'].rolling(window=window_size).std()
    
    # Calculate Z-Score
    # (Value - Mean) / StdDev
    df['z_score'] = (df['gross_revenue'] - df['rolling_mean']) / df['rolling_std']
    
    # Filter for anomalies
    anomalies = df[df['z_score'].abs() > threshold].copy()
    
    return anomalies

def alert(anomalies):
    """
    Print alerts to stdout. 
    In a real system, this would POST to a Slack/Discord webhook.
    """
    if anomalies.empty:
        print("\nNo anomalies detected (Threshold=2.0, Window=7d).")
        return

    print(f"\n[ALERT] Detected {len(anomalies)} anomalies!")
    print("-" * 60)
    print(f"{'Date':<12} | {'Revenue':<12} | {'Z-Score':<10} | {'Mean (7d)':<12}")
    print("-" * 60)
    
    for _, row in anomalies.iterrows():
        date_str = row['metric_date'].strftime('%Y-%m-%d')
        revenue = f"${row['gross_revenue']:,.2f}"
        z_score = f"{row['z_score']:.2f}"
        mean_val = f"${row['rolling_mean']:,.2f}"
        
        print(f"{date_str:<12} | {revenue:<12} | {z_score:<10} | {mean_val:<12}")
    
    print("-" * 60)
    
    if WEBHOOK_URL:
        print(f"Sending alerts to {WEBHOOK_URL} (Mock)... SENT.")

if __name__ == "__main__":
    df = get_data()
    print(f"Loaded {len(df)} days of data.")
    
    anomalies = detect_anomalies(df)
    alert(anomalies)
