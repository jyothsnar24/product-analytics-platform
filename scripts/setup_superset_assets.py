import sys
import os

# Ensure we can import superset
# It should be in path in the container
from superset.app import create_app

app = create_app()
app.app_context().push()

from superset import db, security_manager
from superset.models.core import Database
from superset.connectors.sqla.models import SqlaTable
from superset.models.slice import Slice
from superset.models.dashboard import Dashboard

def create_database():
    print("Creating Database connection...")
    db_name = "Analytics"
    sqlalchemy_uri = os.getenv("SQLALCHEMY_DATABASE_URI") # Use the same URI as metadata for now, or construct strictly
    # Actually metadata URI is fine if it points to the same postgres DB 'analytics'.
    
    database = db.session.query(Database).filter_by(database_name=db_name).first()
    if not database:
        database = Database(database_name=db_name, sqlalchemy_uri=sqlalchemy_uri)
        db.session.add(database)
        db.session.commit()
        print(f"Database '{db_name}' created.")
    else:
        print(f"Database '{db_name}' already exists.")
    return database

def create_dataset(database, table_name, schema="public"):
    print(f"Creating dataset for {schema}.{table_name}...")
    dataset = db.session.query(SqlaTable).filter_by(table_name=table_name, database_id=database.id).first()
    if not dataset:
        dataset = SqlaTable(table_name=table_name, schema=schema, database=database)
        db.session.add(dataset)
        db.session.commit()
        dataset.fetch_metadata()
        db.session.commit()
        print(f"Dataset '{table_name}' created.")
    else:
        print(f"Dataset '{table_name}' already exists.")
    return dataset

def create_dashboard(title, slug):
    print(f"Creating dashboard '{title}'...")
    dashboard = db.session.query(Dashboard).filter_by(slug=slug).first()
    if not dashboard:
        dashboard = Dashboard(dashboard_title=title, slug=slug, published=True)
        db.session.add(dashboard)
        db.session.commit()
        print(f"Dashboard '{title}' created.")
    else:
        print(f"Dashboard '{title}' already exists.")
    return dashboard

def main():
    try:
        database = create_database()
        
        # Add Marts
        create_dataset(database, "mart_kpis_daily", schema="public")
        create_dataset(database, "mart_retention_cohorts", schema="public")
        create_dataset(database, "mart_delivery_sla", schema="public")
        
        # Create Dashboard
        create_dashboard("Executive Overview", "executive_overview")
        
        print("Assets creation completed successfully.")
    except Exception as e:
        print(f"Error creating assets: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
