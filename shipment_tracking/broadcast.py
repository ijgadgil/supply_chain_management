from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

channel_layer = get_channel_layer()

def broadcast_shipment_update(shipment_update):
    group_name = f'shipment_{shipment_update.shipment.id}'
    data = {
        'status': shipment_update.status,
        'location': shipment_update.location,
        'notes': shipment_update.notes,
        'timestamp': shipment_update.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
        'latitude': shipment_update.latitude,    # Add latitude
        'longitude': shipment_update.longitude,  # Add longitude
    }

    async_to_sync(channel_layer.group_send)(
        group_name,
        {"type": "shipment_update", "data": data}
    )
