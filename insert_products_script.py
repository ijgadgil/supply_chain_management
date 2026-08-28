import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supplychain_management.settings')  # Adjust your settings module

django.setup()

from inventory.models import Product, Supplier

suppliers = Supplier.objects.all()
products_to_create = []

categories = ['Dairy', 'Beverages', 'Bakery', 'Snacks', 'Frozen']

for supplier in suppliers:
    for i in range(1, 6):  # 5 products per supplier
        name = f"{supplier.name} Product{i}"
        sku = f"SKU-{supplier.id}-{i}"
        price = round(random.uniform(10, 100), 2)
        category = random.choice(categories)
        promotion = random.choice([True, False])

        product = Product(
            name=name,
            sku=sku,
            supplier=supplier,
            price=price,
            reorder_level=random.randint(5, 20),
            category=category,
            promotion=promotion
        )
        products_to_create.append(product)

Product.objects.bulk_create(products_to_create)

print(f'Inserted {len(products_to_create)} products successfully.')
