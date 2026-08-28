import pandas as pd
from sklearn.model_selection import train_test_split

# Load full demand data
df_demand = pd.read_csv('product_demand.csv')

# Split demand data into 80% train, 20% test
train_df, test_df = train_test_split(df_demand, test_size=0.2, random_state=42)

# Save splits to CSV
train_df.to_csv('demand_train.csv', index=False)
test_df.to_csv('demand_test.csv', index=False)

print('Data split done: train and test CSV files saved.')
