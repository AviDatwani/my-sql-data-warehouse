import pandas as pd
from sqlalchemy import create_engine

engine = create_engine('postgresql://myuser:mypassword@localhost:5432/mywarehouse')

# Query the monthly revenue table
df = pd.read_sql("SELECT * FROM gold_monthly_revenue", engine)
print("Monthly Revenue by Customer:")
print(df)

print("\nProduct Performance:")
df2 = pd.read_sql("SELECT * FROM gold_product_performance", engine)
print(df2)