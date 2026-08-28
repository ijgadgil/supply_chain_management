import pandas as pd

# Load products and demand history
df_products = pd.read_csv('products.csv')
df_history = pd.read_csv('demand_history_full.csv')

# Aggregate features per product_id
agg_funcs = {
    'price': 'mean',              # average price
    'promotion': 'mean',          # fraction of promotion days
    'quantity': 'mean',           # average demand
}

df_features = df_history.groupby('product_id').agg(agg_funcs).reset_index()

# Rename productid to id to merge with products.csv
df_features.rename(columns={'product_id': 'id',
                            'price': 'avg_price',
                            'promotion': 'promo_fraction',
                            'quantity': 'avg_quantity'}, inplace=True)

# Merge aggregated features into products.csv
df_merged = pd.merge(df_products, df_features, on='id', how='left')

# Fill NaN with 0 or suitable default
df_merged.fillna({'avg_price': 0, 'promo_fraction': 0, 'avg_quantity': 0}, inplace=True)

# Save back to CSV (overwrite or new file)
df_merged.to_csv('products_with_features.csv', index=False)

print("Features added and saved to products_with_features.csv")
