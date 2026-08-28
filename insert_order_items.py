import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supplychain_management.settings')  # Replace if needed
django.setup()

from order.models import Order, OrderItem
from inventory.models import Product

orders = Order.objects.all()
products = list(Product.objects.all())

order_items_to_create = []

for order in orders:
    num_items = random.randint(1, 5)  # 1 to 5 items per order
    order_products = random.sample(products, num_items)
    
    for product in order_products:
        quantity = random.randint(1, 20)
        item = OrderItem(
            order=order,
            product=product,
            quantity=quantity
        )
        order_items_to_create.append(item)

OrderItem.objects.bulk_create(order_items_to_create)

print(f'Inserted {len(order_items_to_create)} order items successfully.')
