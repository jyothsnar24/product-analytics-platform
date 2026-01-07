import os
import sys
import sqlalchemy
from sqlalchemy import text

# Database Connection
db_user = os.getenv('POSTGRES_USER', 'admin')
db_pass = os.getenv('POSTGRES_PASSWORD', 'admin')
db_host = os.getenv('POSTGRES_HOST', 'localhost')
db_port = os.getenv('POSTGRES_PORT', '5432')
db_name = os.getenv('POSTGRES_DB', 'analytics')

connection_string = f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
engine = sqlalchemy.create_engine(connection_string)

def run_check(name, query, check_fn):
    print(f"Running check: {name} ... ", end="")
    try:
        with engine.connect() as conn:
            result = conn.execute(text(query)).mappings().all()
            check_fn(result)
        print("PASS")
        return True
    except AssertionError as e:
        print(f"FAIL - {e}")
        return False
    except Exception as e:
        print(f"ERROR - {e}")
        return False

# Checks
checks_passed = []

# 1. Fact Orders Integrity
# Note: dbt configured with +schema: marts, so likely public_marts or marts schema depending on profile.
# We will try public_marts first as verified common pattern.
table_name = "public_marts.fact_orders"

def check_orders_count(rows):
    count = rows[0]['count']
    assert count > 0, f"Expected > 0 rows in {table_name}, got {count}"
    assert count < 10000000, f"Expected < 10M rows in {table_name}, got {count}"

checks_passed.append(run_check(
    "fact_orders_row_count",
    f"SELECT count(*) as count FROM {table_name}",
    check_orders_count
))

def check_orders_id_nulls(rows):
    count = rows[0]['count']
    assert count == 0, f"Expected 0 null order_ids in {table_name}, got {count}"

checks_passed.append(run_check(
    "fact_orders_null_ids",
    f"SELECT count(*) as count FROM {table_name} WHERE order_id IS NULL",
    check_orders_id_nulls
))

# 2. KPI Logic
def check_kpi_values(rows):
    for row in rows:
        rev = row['gross_revenue']
        aov = row['avg_order_value']
        assert rev >= 0, f"Negative revenue found: {rev}"
        assert aov >= 0, f"Negative AOV found: {aov}"
        assert aov < 5000, f"AOV suspiciously high: {aov}"

checks_passed.append(run_check(
    "mart_kpis_logic",
    "SELECT gross_revenue, avg_order_value FROM public.mart_kpis_daily",
    check_kpi_values
))

if all(checks_passed):
    print("\nAll Data Quality Checks Succeeded!")
    sys.exit(0)
else:
    print("\nSome Data Quality Checks Failed.")
    sys.exit(1)
