import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supplychain_management.settings')  # Replace if needed
django.setup()

from inventory.models import Product, Inventory

products = Product.objects.all()
inventory_to_create = []

for product in products:
    inventory = Inventory(
        product=product,
        quantity=random.randint(10, 200),
    )
    inventory_to_create.append(inventory)

Inventory.objects.bulk_create(inventory_to_create)

print(f'Inserted {len(inventory_to_create)} inventory records successfully.')
