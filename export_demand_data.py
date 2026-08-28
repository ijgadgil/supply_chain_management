import os
import django
import pandas as pd

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supplychain_management.settings')
django.setup()

from demand_forecast.models import DemandHistory
from inventory.models import Product

qs = DemandHistory.objects.select_related('product').all()

data = []
for dh in qs:
    product = dh.product
    data.append({
        'product_id': product.id,
        'date': dh.date,
        'quantity': dh.quantity,
        'category': product.category,
        'promotion': int(product.promotion),  # convert boolean to int
        'launch_date': product.launch_date.isoformat() if product.launch_date else None,
        'price': float(product.price),
        'reorder_level': product.reorder_level,
        'active': int(product.active),
    })

df = pd.DataFrame(data)
df.to_csv('demand_history_full.csv', index=False)

print(f"Exported {len(df)} rows to demand_history_full.csv")
