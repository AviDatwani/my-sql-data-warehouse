import pandas as pd
from sqlalchemy import create_engine

# --------------------------------------------------
# 1. CONNECT TO POSTGRES
# --------------------------------------------------
# This is the "address" of our database running in Docker
DATABASE_URL = 'postgresql://myuser:mypassword@localhost:5432/mywarehouse'
engine = create_engine(DATABASE_URL)

print("🔌 Connected to PostgreSQL")

# --------------------------------------------------
# 2. BRONZE LAYER: Load raw CSVs into database
# --------------------------------------------------
orders_df = pd.read_csv('data/orders.csv')
customers_df = pd.read_csv('data/customers.csv')

# Write to PostgreSQL tables (if exists, replace)
orders_df.to_sql('bronze_orders', engine, if_exists='replace', index=False)
customers_df.to_sql('bronze_customers', engine, if_exists='replace', index=False)

print("✅ Bronze layer: raw tables created")

# --------------------------------------------------
# 3. SILVER LAYER: Clean and prepare data
# --------------------------------------------------
# Clean customers: remove rows with missing email, strip whitespace from names
customers_clean = customers_df.dropna(subset=['email'])
customers_clean['name'] = customers_clean['name'].str.strip()

# Clean orders: calculate line_total, remove duplicate order_ids
orders_clean = orders_df.copy()
orders_clean['order_date'] = pd.to_datetime(orders_clean['order_date']) # NEW LINE
orders_clean['line_total'] = orders_clean['quantity'] * orders_clean['price']
orders_clean = orders_clean.drop_duplicates(subset=['order_id'], keep='first')

# Write silver tables
customers_clean.to_sql('silver_customers', engine, if_exists='replace', index=False)
orders_clean.to_sql('silver_orders', engine, if_exists='replace', index=False)

print("✅ Silver layer: cleaned tables created")

# --------------------------------------------------
# 4. GOLD LAYER: Business aggregates
# --------------------------------------------------
# Gold table 1: Monthly revenue per customer
query_monthly = """
SELECT 
    o.customer_id,
    c.name,
    EXTRACT(YEAR FROM o.order_date) AS year,
    EXTRACT(MONTH FROM o.order_date) AS month,
    SUM(o.line_total) AS total_revenue
FROM silver_orders o
JOIN silver_customers c ON o.customer_id = c.customer_id
GROUP BY o.customer_id, c.name, year, month
"""
monthly_revenue = pd.read_sql(query_monthly, engine)
monthly_revenue.to_sql('gold_monthly_revenue', engine, if_exists='replace', index=False)

# Gold table 2: Product performance
query_products = """
SELECT 
    product_id,
    SUM(quantity) AS total_quantity_sold,
    SUM(line_total) AS total_revenue
FROM silver_orders
GROUP BY product_id
"""
product_perf = pd.read_sql(query_products, engine)
product_perf.to_sql('gold_product_performance', engine, if_exists='replace', index=False)

print("✅ Gold layer: aggregated tables created")

# --------------------------------------------------
# 5. DATA QUALITY CHECK
# --------------------------------------------------
null_check = pd.read_sql("SELECT COUNT(*) as cnt FROM silver_orders WHERE customer_id IS NULL", engine)
if null_check['cnt'].iloc[0] > 0:
    print("⚠️ WARNING: Some orders have missing customer_id")
else:
    print("✅ Quality check passed: no missing customer_ids")

print("\n🎉 ETL pipeline finished successfully!")