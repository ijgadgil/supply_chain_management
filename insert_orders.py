import os
import django
import random
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supplychain_management.settings')  # Adjust if needed
django.setup()

from accounts.models import User
from inventory.models import Supplier
from order.models import Order

retailers = User.objects.filter(role='retailer')
suppliers = Supplier.objects.all()

orders_to_create = []

# We cannot set created_at directly as it's auto now_add, but we can create orders normally.
# Status will default to 'pending'.

for retailer in retailers:
    for _ in range(5):  # 5 orders per retailer
        supplier = random.choice(suppliers).user
        order = Order(
            retailer=retailer,
            supplier=supplier,
            # created_at is auto-generated
            # status defaults to 'pending'
        )
        orders_to_create.append(order)

Order.objects.bulk_create(orders_to_create)

print(f'Inserted {len(orders_to_create)} orders successfully.')
