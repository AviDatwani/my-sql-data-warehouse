# End-to-End Data Warehouse with Medallion Architecture

## 📌 Project Overview

This project implements a **complete, production‑inspired data warehouse** for a mock e‑commerce company. The goal is to ingest raw operational data (customer and order CSVs), transform it through a three‑layer **Medallion Architecture** (Bronze → Silver → Gold), and deliver clean, aggregated business tables ready for analytics and reporting.

The pipeline is fully containerized using **Docker + PostgreSQL** and orchestrated via a **Python ETL script** (extensible to Apache Airflow). It demonstrates core data engineering skills: data ingestion, cleaning, deduplication, aggregation, and automated data quality checks.

---

## 🏗️ Architecture

┌─────────────────────────────────────────────────────────────────┐
│ Raw Data Sources (CSV) │
│ orders.csv customers.csv │
└───────────────────────────┬─────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────┐
│ BRONZE LAYER │
│ - Raw, unmodified landing tables │
│ - bronze_orders, bronze_customers │
│ - Preserves original data for traceability │
└───────────────────────────┬─────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────┐
│ SILVER LAYER │
│ - Cleaned, deduplicated, typed data │
│ - silver_orders (with line_total, no duplicates) │
│ - silver_customers (no missing emails, trimmed names) │
│ - Data quality constraints applied │
└───────────────────────────┬─────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────┐
│ GOLD LAYER │
│ - Business‑ready aggregated tables │
│ - gold_monthly_revenue (customer revenue by month) │
│ - gold_product_performance (quantity & revenue per product) │
│ - Directly consumable by BI tools (Power BI, Tableau) │
└─────────────────────────────────────────────────────────────────┘

text

---

## 🛠️ Technology Stack

| Component          | Technology                                      |
|--------------------|-------------------------------------------------|
| **Containerization** | Docker, Docker Compose                        |
| **Database**         | PostgreSQL 15                                  |
| **ETL Scripting**    | Python 3.10+                                   |
| **Data Processing**  | Pandas, SQLAlchemy, psycopg2                   |
| **Version Control**  | Git, GitHub                                    |
| **Potential Future** | Apache Airflow, dbt, Great Expectations        |

---

## 📂 Repository Structure
my_sql_warehouse/
├── docker-compose.yml # PostgreSQL container definition
├── etl.py # Main ETL pipeline script
├── query.py # Example query script to verify results
├── data/ # Raw CSV sources (Bronze input)
│ ├── orders.csv
│ └── customers.csv
├── postgres_data/ # Persistent volume (auto‑created)
└── README.md # This file


---

## 🚀 Getting Started (Step‑by‑Step)

### Prerequisites

- **Docker Desktop** (Windows/Mac) or **Docker Engine + Compose** (Linux)
- **Python 3.10+** with `pip`
- **Git** (optional, for cloning)

### 1. Clone or Create the Project

If you haven't already, create the project folder and files as described in the setup guide.  
Or clone from your GitHub repository:

```bash
git clone https://github.com/yourusername/my_sql_warehouse.git
cd my_sql_warehouse

### 2.Start PostgreSQL with Docker Compose
### bash
docker-compose up -d
This command:

Pulls the postgres:15 image if not already present

Creates a container named my_postgres

Sets up a database mywarehouse with user myuser / password mypassword

Maps port 5432 to your host

Creates a persistent volume ./postgres_data to keep data between container restarts

Verify the container is running:

### bash
docker ps
### 3. Install Python Dependencies
### bash
pip install pandas psycopg2-binary sqlalchemy
### 4. Run the ETL Pipeline
### bash
python etl.py
Expected output:

text
🔌 Connected to PostgreSQL
✅ Bronze layer: raw tables created
✅ Silver layer: cleaned tables created
✅ Gold layer: aggregated tables created
✅ Quality check passed: no missing customer_ids

🎉 ETL pipeline finished successfully!
### 5. Query the Results
### bash
python query.py
Or connect directly using any PostgreSQL client (psql, DBeaver, pgAdmin) with:

Parameter	Value
Host	localhost
Port	5432
Database	mywarehouse
User	myuser
Password	mypassword
🔍 Detailed ETL Logic
Bronze Layer (Raw Ingestion)
Reads CSV files as‑is using pandas.read_csv().

Writes to PostgreSQL tables bronze_orders and bronze_customers with if_exists='replace'.

No transformations applied – serves as a raw history layer.

Silver Layer (Cleaning & Deduplication)
Table	Operations
silver_customers	Remove rows with null email, strip whitespace from names.
silver_orders	Convert order_date to proper datetime type, calculate line_total = quantity * price, drop duplicate order_id (keep first occurrence).
Why these matter:

Clean strings prevent downstream join failures.

Correct date types enable time‑based aggregations (EXTRACT(YEAR/MONTH)).

Deduplication ensures unique grain (one row per order).

Gold Layer (Business Aggregates)
gold_monthly_revenue: Joins silver_orders and silver_customers, groups by customer and month. Answers: Which customers bring the most revenue each month?

gold_product_performance: Groups silver_orders by product_id. Answers: What are our top‑selling products by quantity and revenue?

Both tables are written back to PostgreSQL as materialized tables for fast querying.

Data Quality Check
A simple but effective check is performed after the Silver layer:
Does any order have a NULL customer_id?
If yes, a warning is printed. In a production system, this would fail the pipeline and trigger an alert.

📊 Sample Output (Gold Tables)
gold_monthly_revenue
customer_id	name	year	month	total_revenue
201	Alice Lee	2024	1	75.0
202	Bob Chen	2024	1	100.0
203	Carol Davis	2024	1	45.0
gold_product_performance
product_id	total_quantity_sold	total_revenue
P101	3	75.0
P102	1	100.0
P103	3	45.0


📄 License
This project is for portfolio and educational use only. You are free to use, modify, and share it with attribution.