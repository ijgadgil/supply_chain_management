import os
import django
import pandas as pd

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supplychain_management.settings')
django.setup()

from order.models import OrderItem

order_items = OrderItem.objects.all()
data = [{
    'order_id': oi.order.id,
    'product_id': oi.product.id if oi.product else None,
} for oi in order_items if oi.product is not None]

df = pd.DataFrame(data)
df.to_csv('orders.csv', index=False)

print(f'Exported {len(df)} order items to orders.csv')
