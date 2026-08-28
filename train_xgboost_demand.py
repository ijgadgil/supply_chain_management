import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.metrics import mean_squared_error, mean_absolute_error
import pickle

# 1. Load data
df = pd.read_csv('demand_history_full.csv', parse_dates=['date', 'launch_date'])

# 2. Sort by product and date
df = df.sort_values(['product_id', 'date'])

# 3. Create lag features for quantity (1, 7, 14 days ago)
for lag in [1, 7, 14]:
    df[f'lag_{lag}'] = df.groupby('product_id')['quantity'].shift(lag)

# 4. Moving averages
df['ma_7'] = df.groupby('product_id')['quantity'].transform(lambda x: x.shift(1).rolling(window=7).mean())
df['ma_14'] = df.groupby('product_id')['quantity'].transform(lambda x: x.shift(1).rolling(window=14).mean())

# 5. Date features
df['day_of_week'] = df['date'].dt.dayofweek
df['month'] = df['date'].dt.month
df['day'] = df['date'].dt.day

# 6. Days since launch
df['days_since_launch'] = (df['date'] - df['launch_date']).dt.days
df['days_since_launch'] = df['days_since_launch'].fillna(-1)

# 7. Category encoding
df['category'] = df['category'].fillna('unknown')
df['category_enc'] = df['category'].astype('category').cat.codes

# 8. Fill missing lag/moving average features with zero
df.fillna(0, inplace=True)

# 9. Select features and target
features = ['lag_1', 'lag_7', 'lag_14', 'ma_7', 'ma_14', 'day_of_week', 'month', 'day',
            'days_since_launch', 'category_enc', 'promotion', 'price', 'reorder_level', 'active']
target = 'quantity'
X = df[features]
y = df[target]

# 10. Train/Test split by date: last 20% as test
split_date = df['date'].quantile(0.8)
train_idx = df['date'] <= split_date
test_idx = df['date'] > split_date
X_train, y_train = X[train_idx], y[train_idx]
X_test, y_test = X[test_idx], y[test_idx]

# 11. Train XGBoost model
model = xgb.XGBRegressor(
    objective='reg:squarederror',
    learning_rate=0.1,
    max_depth=6,
    n_estimators=100,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42
)
model.fit(X_train, y_train)

# 12. Predict and evaluate
y_pred = model.predict(X_test)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
mae = mean_absolute_error(y_test, y_pred)

print(f'XGBoost RMSE: {rmse:.4f}')
print(f'XGBoost MAE: {mae:.4f}')

# Save the trained model
pickle.dump(model, open('xgboost_demand_model.pkl', 'wb'))
print("Model saved successfully as 'xgboost_demand_model.pkl'")
