import os
import pickle
import pandas as pd

# Adjust path to your model file (assuming model file at project root)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'xgboost_demand_model.pkl')

with open(MODEL_PATH, 'rb') as f:
    model = pickle.load(f)


def prepare_features(product_history_df, forecast_date):
    forecast_date = pd.to_datetime(forecast_date)
    day_of_week = forecast_date.dayofweek
    month = forecast_date.month
    day = forecast_date.day

    lag_1 = product_history_df['quantity'].iloc[-1] if len(product_history_df) >= 1 else 0
    lag_7 = product_history_df['quantity'].iloc[-7:].mean() if len(product_history_df) >= 7 else 0
    lag_14 = product_history_df['quantity'].iloc[-14:].mean() if len(product_history_df) >= 14 else 0

    ma_7 = product_history_df['quantity'].iloc[-7:].mean() if len(product_history_df) >= 7 else 0
    ma_14 = product_history_df['quantity'].iloc[-14:].mean() if len(product_history_df) >= 14 else 0

    # Placeholder for days_since_launch, category_enc, promotion, price, reorder_level, active
    days_since_launch = 10  # replace with actual logic
    category_enc = 0        # replace with actual category encoding
    promotion = 0           # replace with actual promotion value
    price = 0               # replace with actual price
    reorder_level = 0       # replace with actual reorder level
    active = 1              # replace with actual active status

    features = pd.DataFrame({
        'lag_1': [lag_1],
        'lag_7': [lag_7],
        'lag_14': [lag_14],
        'ma_7': [ma_7],
        'ma_14': [ma_14],
        'day_of_week': [day_of_week],
        'month': [month],
        'day': [day],
        'days_since_launch': [days_since_launch],
        'category_enc': [category_enc],
        'promotion': [promotion],
        'price': [price],
        'reorder_level': [reorder_level],
        'active': [active]
    })

    # Make sure feature columns match your trained model column order exactly
    features = features[[
        'lag_1', 'lag_7', 'lag_14', 'ma_7', 'ma_14',
        'day_of_week', 'month', 'day', 'days_since_launch',
        'category_enc', 'promotion', 'price', 'reorder_level', 'active'
    ]]

    return features


def predict_demand(product_history_df, forecast_date):
    features = prepare_features(product_history_df, forecast_date)
    prediction = model.predict(features)[0]
    return max(0, prediction)
