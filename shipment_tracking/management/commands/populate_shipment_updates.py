from django.core.management.base import BaseCommand
from shipment_tracking.models import Shipment, ShipmentUpdate
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Populate ShipmentUpdate table with test update history'

    def handle(self, *args, **kwargs):
        shipments = Shipment.objects.all()
        for shipment in shipments:
            # Create a few sample updates
            updates_data = [
                {'status': "Dispatched", 'location': "Warehouse", 'notes': "Shipment prepared at warehouse."},
                {'status': "In Transit", 'location': "City Hub", 'notes': "Shipment arrived at city hub."},
                {'status': "Out for Delivery", 'location': "Delivery Center", 'notes': "Out for delivery."},
                {'status': "Delivered", 'location': None, 'notes': "Delivered to customer."},
            ]

            # Starting from shipment creation date for timestamps
            base_time = shipment.created_at or datetime.now()

            # Add updates spaced by 1 day each in past
            for i, update_data in enumerate(updates_data):
                timestamp = base_time + timedelta(days=i)
                update, created = ShipmentUpdate.objects.get_or_create(
                    shipment=shipment,
                    status=update_data['status'],
                    location=update_data.get('location', ''),
                    notes=update_data.get('notes', ''),
                    defaults={'timestamp': timestamp}
                )
                if created:
                    self.stdout.write(f"Added update '{update.status}' for shipment {shipment.tracking_number}")

        self.stdout.write(self.style.SUCCESS('ShipmentUpdate table populated!'))
