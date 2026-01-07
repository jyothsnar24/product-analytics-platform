# Product Analytics Platform

A production-grade, end-to-end data platform built with open-source tools. This project demonstrates a full modern data stack implementation suitable for analyzing e-commerce product performance.

## Architecture

*   **Ingestion**: Python scripts (Dagster assets) to load Olist E-Commerce dataset.
*   **Warehouse**: PostgreSQL (Local Docker)
*   **Transformation**: dbt (Data Build Tool) with Staging, Facts, Dimensions, and aggregated Marts.
*   **Orchestration**: Dagster (Asset-based, Python & dbt integration).
*   **Data Quality**: Custom SQL-based Validation logic (Great Expectations equivalent).
*   **Anomaly Detection**: Python Z-Score monitor.
*   **Visualization**: Apache Superset (Automated Setup).

## Prerequisites

*   Docker & Docker Compose
*   Python 3.10+
*   Make (optional, but recommended)

## Quickstart

### 1. Setup

Clone the repo and initialize the environment:

```bash
# Create virtual environment and install dependencies
make setup

# Start infrastructure (Postgres, Dagster, Superset)
make up
```

### 2. Ingestion & Transformation

You can run the entire pipeline via Dagster or CLI.

**Option A: CLI (Makefile)**
```bash
# Download data and load to Postgres
# Note: Requires Kaggle API key or manual download to data/raw/
make ingestion

# Transform data (dbt build)
make transform
```

**Option B: Dagster UI**
1.  Navigate to `http://localhost:3000`
2.  Go to **Assets** -> **Global Asset Lineage**
3.  Click **Materialize All** to run the full pipeline (Ingestion -> dbt -> Marts)

### 3. Monitoring & Quality

Run data quality checks and anomaly detection:

```bash
# Run dbt tests + custom quality script (Row counts, Null checks, KPI logic)
make validate

# Run Anomaly Detection (Revenue Monitoring)
make monitor
```

### 4. Visualization

Apache Superset is pre-configured and available at `http://localhost:8088`.

*   **Username**: `admin`
*   **Password**: `admin`

A pre-built dashboard **"Executive Overview"** is available under the Dashboards tab, connected to the `mart_kpis_daily` dataset.

## Directory Structure

*   `dbt/`: SQL transformation logic.
*   `orchestration/`: Dagster assets, jobs, and schedules.
*   `scripts/`: Python utilities for ingestion, quality, and monitoring.
*   `warehouse/`: Docker configuration for Postgres.
*   `dashboard/`: Superset configuration.
*   `.github/`: CI/CD workflows.

## Environment Variables

See `.env.example` for reference. Key variables:
*   `POSTGRES_USER` / `POSTGRES_PASSWORD`: Database credentials.
*   `SUPERSET_SECRET_KEY`: UI security key.
*   `KAGGLE_USERNAME` / `KAGGLE_KEY`: For automated data download.
