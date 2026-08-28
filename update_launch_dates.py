import os
import django
from datetime import date, timedelta
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supplychain_management.settings')
django.setup()

from inventory.models import Product

products = Product.objects.all()
base_launch_date = date(2025, 1, 1)

for product in products:
    # Assign a random launch date within the past year
    product.launch_date = base_launch_date + timedelta(days=random.randint(0, 365))
    product.save()

print(f'Updated launch_date for {products.count()} products.')
