from django.core.management.base import BaseCommand
from order.models import Order
from shipment_tracking.models import Shipment
import uuid
from datetime import date, timedelta

class Command(BaseCommand):
    help = "Populate shipment table linking existing orders"

    def handle(self, *args, **kwargs):
        orders_without_shipment = Order.objects.filter(shipment__isnull=True)
        count = 0
        for order in orders_without_shipment:
            # Generate a unique tracking number
            tracking_number = str(uuid.uuid4()).split('-')[0].upper()

            # Example estimated delivery: 7 days from order creation
            estimated_delivery = (order.created_at + timedelta(days=7)).date()

            Shipment.objects.create(
                order=order,
                tracking_number=tracking_number,
                carrier='Default Carrier',
                estimated_delivery=estimated_delivery,
                current_status='Prepared'
            )
            count += 1
            self.stdout.write(f"Created shipment for Order #{order.id} with Tracking {tracking_number}")

        self.stdout.write(self.style.SUCCESS(f"Shipment table populated with {count} shipments"))
