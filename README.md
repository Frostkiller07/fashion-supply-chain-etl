# Supply Chain ETL (Makeup Products)

# Overview

This project implements an end-to-end ETL (Extract, Transform, Load) pipeline for analyzing supply chain data of a fashion & beauty startup.

The pipeline:

Ingests raw CSV supply chain data

Cleans and transforms it into analytics-ready fact data

Loads results into a database

Runs automated data quality checks

Supports MySQL as the primary database with a SQLite fallback for quick local runs

End-to-end ETL pipeline using **Python + MySQL + SQL views** to analyze a fashion & beauty startup's supply chain.


# Tech Stack

Python 3.9+

SQLAlchemy (database abstraction)

MySQL (primary database)

SQLite (fallback / local testing)

Pandas (data transformation)

## What this project does
- **Extracts** raw CSV supply chain data
- **Transforms** it (cleaning, standardization, derived KPIs)
- **Loads** it into a MySQL database
- Builds **KPI SQL views** and runs **data quality checks**

## Quick start

1) Create a MySQL database (local, cloud, or via Docker)
MySQL Setup (Required)

Before running the ETL pipeline with MySQL, you must create the database manually.

Log into MySQL as an admin or privileged user:

CREATE DATABASE IF NOT EXISTS supply_chain;

CREATE USER IF NOT EXISTS 'sc_user'@'localhost'
IDENTIFIED BY 'sc_pass';

Grant access to your application user:

GRANT ALL PRIVILEGES ON supply_chain.* TO 'sc_user'@'localhost';
FLUSH PRIVILEGES;


2) Create & Activate Virtual Environment (Recommended)
Windows (Command Prompt / PowerShell)
python -m venv .venv
.\.venv\Scripts\activate

macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

3) Install Dependencies
pip install -r requirements.txt

4) Run with MySQL (Primary Mode)
Set database connection

Windows (cmd):

set DATABASE_URL=mysql+pymysql://sc_user:sc_pass@localhost:3306/supply_chain


macOS / Linux:

export DATABASE_URL=mysql+pymysql://sc_user:sc_pass@localhost:3306/supply_chain


Run the pipeline
python scripts/etl_pipeline.py

5) Run with SQLite (Fallback Mode)

If DATABASE_URL is not set, the pipeline automatically uses SQLite.

python scripts/etl_pipeline.py


This creates a local database file:

supply_chain.db


No setup required.



## Outputs
- Cleaned dataset: `data/processed/fact_supply_chain.csv`
- MySQL table: `fact_supply_chain` (plus KPI views)
- KPI views: `sql/views_kpis.sql`
- Data quality checks: `sql/quality_checks.sql`


## Notes
- The pipeline auto-standardizes column names and handles duplicate column names (e.g., both `Lead time` and `Lead times`) safely.

### Switching back to SQLite (dev fallback)

If you don't set `DATABASE_URL`, the project will fall back to a local SQLite file
at `supply_chain.db`.

## Tableau Dashboard Insights

The dashboard highlights strong overall profitability, identifies high-risk suppliers based on defect rates, and reveals inventory imbalances across SKUs. It enables proactive decisions on cost optimization, supplier quality improvement, and inventory replenishment.