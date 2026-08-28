from django.urls import path
from shipment_tracking import consumers

websocket_urlpatterns = [
    path("ws/shipments/<str:shipment_id>/", consumers.ShipmentConsumer.as_asgi()),
]
