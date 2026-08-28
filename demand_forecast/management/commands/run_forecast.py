from django.core.management.base import BaseCommand
from demand_forecast.models import DemandHistory, DemandForecast
from inventory.models import Product
from datetime import date, timedelta
import random
import pandas as pd

class Command(BaseCommand):
    help = 'Generate synthetic demand and forecast next day'

    def handle(self, *args, **kwargs):
        self.stdout.write("Generating synthetic demand data...")
        self.generate_synthetic_demand()
        self.stdout.write("Demand data generated.")

        self.stdout.write("Running demand forecast...")
        self.forecast_demand()
        self.stdout.write("Demand forecast completed.")

    def generate_synthetic_demand(self):
        products = Product.objects.all()
        base_date = date.today() - timedelta(days=90)

        for product in products:
            for day in range(90):
                demand_date = base_date + timedelta(days=day)
                quantity = random.randint(5, 25)
                DemandHistory.objects.update_or_create(
                    product=product, date=demand_date, defaults={'quantity': quantity}
                )

    def forecast_demand(self):
        products = Product.objects.all()
        today = date.today()

        for product in products:
            history = DemandHistory.objects.filter(product=product).order_by('date')
            if not history.exists():
                continue

            data = pd.DataFrame.from_records(
                history.values('date', 'quantity')
            ).set_index('date')

            data['moving_avg'] = data['quantity'].rolling(window=7).mean()
            forecast_qty = data['moving_avg'].iloc[-1]

            forecast_date = today + timedelta(days=1)
            DemandForecast.objects.update_or_create(
                product=product,
                forecast_date=forecast_date,
                defaults={'forecast_quantity': forecast_qty}
            )
