import pandas as pd

# Load uploaded data file
df = pd.read_csv('paste.txt', parse_dates=['date'])

# Aggregate demand for the most recent date per product
latest_date = df['date'].max()
df_latest = df[df['date'] == latest_date]

# Select product_id and demand quantity
df_demand = df_latest[['product_id', 'quantity']].copy()
df_demand.rename(columns={'quantity': 'demand'}, inplace=True)

# Save demand to CSV for GNN training
df_demand.to_csv('product_demand.csv', index=False)

print(f"Saved demand per product for {len(df_demand)} products to 'product_demand.csv'")
