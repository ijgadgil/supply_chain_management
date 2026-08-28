from django.db import models
from inventory.models import Product  # Assuming you have Product model in inventory app

class DemandHistory(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    date = models.DateField()
    quantity = models.PositiveIntegerField()

    class Meta:
        unique_together = ('product', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.product.name} demand on {self.date}: {self.quantity}"

class DemandForecast(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    forecast_date = models.DateField()
    forecast_quantity = models.FloatField()

    class Meta:
        unique_together = ('product', 'forecast_date')
        ordering = ['-forecast_date']

    def __str__(self):
        return f"Forecast for {self.product.name} on {self.forecast_date}: {self.forecast_quantity:.2f}"
