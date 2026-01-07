# Variables
# Detect OS and set VENV path
ifeq ($(OS),Windows_NT)
    VENV_BIN := venv/Scripts
    PYTHON_EXEC := python
else
    VENV_BIN := venv/bin
    PYTHON_EXEC := python3
endif

PYTHON := $(VENV_BIN)/python
PIP := $(VENV_BIN)/pip
DAGSTER_HOME := $(shell pwd)/dagster_home

.PHONY: up down ingest dbt dagster setup clean venv

help:
	@echo "Product Analytics Platform"
	@echo "--------------------------"
	@echo "make venv     - Create virtual environment"
	@echo "make setup    - Install dependencies into venv"
	@echo "make up       - Start all services (Postgres, Dagster, Superset)"
	@echo "make down     - Stop all services"
	@echo "make ingest   - Run data ingestion scripts (uses venv)"
	@echo "make dbt      - Run dbt build (uses venv)"
	@echo "make dagster  - Start local Dagster dev (uses venv)"
	@echo "make clean    - Remove temp files"

venv:
	$(PYTHON_EXEC) -m venv venv

setup: venv
	$(PIP) install -r requirements.txt
	$(VENV_BIN)/pre-commit install || echo "Pre-commit not installed yet"

up:
	docker-compose up -d

down:
	docker-compose down

ingest:
	$(PYTHON) scripts/download_olist.py
	$(PYTHON) scripts/load_raw_to_postgres.py

dbt:
	cd dbt && ../$(VENV_BIN)/dbt build

dagster:
	$(VENV_BIN)/dagster dev -f orchestration/dagster_app/defs.py

validate:
	cd dbt && ../$(VENV_BIN)/dbt test
	$(PYTHON) scripts/run_data_quality.py

monitor:
	$(PYTHON) scripts/detect_anomalies.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
