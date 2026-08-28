import os
import django
import random
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supplychain_management.settings')  # Replace if needed
django.setup()

from inventory.models import Product
from demand_forecast.models import DemandHistory

products = Product.objects.all()
demand_history_to_create = []

start_date = date(2025, 1, 1)
num_days = 30  # Number of historical days you want records for

for product in products:
    for day_offset in range(num_days):
        demand_date = start_date + timedelta(days=day_offset)
        quantity = random.randint(20, 100)  # Example quantity range
        demand_record = DemandHistory(
            product=product,
            date=demand_date,
            quantity=quantity
        )
        demand_history_to_create.append(demand_record)

DemandHistory.objects.bulk_create(demand_history_to_create)

print(f'Inserted {len(demand_history_to_create)} demand history records successfully.')
