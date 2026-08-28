import os
import pickle
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction
from datetime import date, timedelta
import pandas as pd
import uuid
from .models import OrderItem
from order.models import Order  # Import Order to create shipment
from shipment_tracking.models import Shipment  # Import Shipment model
from demand_forecast.models import DemandHistory, DemandForecast


# Lazy load the XGBoost model only when needed
xgb_model = None


def get_xgb_model():
    global xgb_model
    if xgb_model is None:
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        MODEL_PATH = os.path.join(BASE_DIR, 'xgboost_demand_model.pkl')
        xgb_model = pickle.load(open(MODEL_PATH, 'rb'))
    return xgb_model


@receiver(post_save, sender=OrderItem)
def update_demand_history(sender, instance, created, **kwargs):
    
    print(f"Signal triggered for OrderItem: {instance}, created={created}")  # Debug print

    if created:
        def update():
            product = instance.product
            today = date.today()

            # Update DemandHistory quantity for the product on today's date
            demand_history, created_flag = DemandHistory.objects.get_or_create(
                product=product,
                date=today,
                defaults={'quantity': 0}  # default quantity is zero if not found
            )
            demand_history.quantity += instance.quantity
            demand_history.save()
            print(f"DemandHistory updated for product {product} on {today} with quantity {demand_history.quantity}")

            # Extract features for prediction
            features = extract_features_for_product(product, today)

            # Predict demand using lazy-loaded model
            model = get_xgb_model()
            predicted_demand = model.predict(features)[0]

            # Update or create Forecast
            DemandForecast.objects.update_or_create(
                product=product,
                forecast_date=today,
                defaults={'forecast_quantity': predicted_demand}
            )
            print(f"DemandForecast updated for product {product} on {today} with predicted demand {predicted_demand}")

            # *** Additional code to create Shipment when OrderItem is created ***
            order = instance.order  # get the order object linked to the order item

            # Check if shipment already exists for this order
            if not Shipment.objects.filter(order=order).exists():
                tracking_number = str(uuid.uuid4()).split('-')[0].upper()
                estimated_delivery = (order.created_at + timedelta(days=7)).date()

                Shipment.objects.create(
                    order=order,
                    tracking_number=tracking_number,
                    carrier='Default Carrier',
                    estimated_delivery=estimated_delivery,
                    current_status='Prepared'
                )
                print(f"Shipment created for Order #{order.id} with tracking {tracking_number}")

        transaction.on_commit(update)


def extract_features_for_product(product, today):
    CATEGORY_MAPPING = {
        'electronics': 0,
        'furniture': 1,
        'clothing': 2,
        # Add your categories here as needed
    }

    def get_lag(days_ago):
        lag_date = today - timedelta(days=days_ago)
        try:
            return DemandHistory.objects.get(product=product, date=lag_date).quantity
        except DemandHistory.DoesNotExist:
            return 0

    def get_moving_avg(window):
        total = 0
        count = 0
        for day_offset in range(1, window + 1):
            q = get_lag(day_offset)
            total += q
            count += 1
        return total / count if count > 0 else 0

    if hasattr(product, 'launch_date') and product.launch_date:
        days_since_launch = (today - product.launch_date).days
    else:
        days_since_launch = -1

    category = getattr(product, 'category', None)
    if hasattr(category, 'id'):
        category_enc = int(category.id)
    elif isinstance(category, str):
        category_enc = int(CATEGORY_MAPPING.get(category.lower(), -1))
    else:
        category_enc = -1

    promotion = getattr(product, 'promotion', 0)
    try:
        promotion = int(promotion)
    except (TypeError, ValueError):
        promotion = 0

    price = getattr(product, 'price', 0)
    try:
        price = float(price)
    except (TypeError, ValueError):
        price = 0.0

    reorder_level = getattr(product, 'reorder_level', 0)
    try:
        reorder_level = int(reorder_level)
    except (TypeError, ValueError):
        reorder_level = 0

    active = getattr(product, 'active', 1)
    try:
        active = int(active)
    except (TypeError, ValueError):
        active = 1

    data = {
        'lag_1': [int(get_lag(1))],
        'lag_7': [int(get_lag(7))],
        'lag_14': [int(get_lag(14))],
        'ma_7': [float(get_moving_avg(7))],
        'ma_14': [float(get_moving_avg(14))],
        'day_of_week': [int(today.weekday())],
        'month': [int(today.month)],
        'day': [int(today.day)],
        'days_since_launch': [int(days_since_launch)],
        'category_enc': [category_enc],
        'promotion': [promotion],
        'price': [price],
        'reorder_level': [reorder_level],
        'active': [active],
    }

    features_df = pd.DataFrame(data)
    features_df = features_df[
        [
            'lag_1', 'lag_7', 'lag_14', 'ma_7', 'ma_14', 'day_of_week',
            'month', 'day', 'days_since_launch', 'category_enc', 'promotion',
            'price', 'reorder_level', 'active'
        ]
    ]

    return features_df
