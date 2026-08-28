from django.core.management.base import BaseCommand
import pandas as pd
from demand_forecast.models import DemandHistory
from inventory.models import Product

class Command(BaseCommand):
    help = "Export DemandHistory and Product data to CSV files"

    def handle(self, *args, **options):
        # Export DemandHistory
        qs_demand = DemandHistory.objects.select_related('product').all().values(
            'date', 'product_id', 'product__name', 'quantity'
        )
        df_demand = pd.DataFrame.from_records(qs_demand)
        df_demand.to_csv('demand_history.csv', index=False)
        self.stdout.write(self.style.SUCCESS('Exported demand_history.csv'))

        # Export Product
        qs_product = Product.objects.all().values()
        df_product = pd.DataFrame.from_records(qs_product)
        df_product.to_csv('products.csv', index=False)
        self.stdout.write(self.style.SUCCESS('Exported products.csv'))
