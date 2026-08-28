import os
import django
import pandas as pd

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supplychain_management.settings')
django.setup()

from inventory.models import Product

products = Product.objects.all()
data = [{
    'id': p.id,
    'name': p.name,
    'category': p.category or 'unknown',
} for p in products]

df = pd.DataFrame(data)
df.to_csv('products.csv', index=False)

print(f'Exported {len(df)} products to products.csv')
