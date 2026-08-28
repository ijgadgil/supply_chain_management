import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ShipmentConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.shipment_id = self.scope['url_route']['kwargs']['shipment_id']
        self.group_name = f'shipment_{self.shipment_id}'

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def shipment_update(self, event):
        # Send update data to WebSocket
        await self.send(text_data=json.dumps(event["data"]))
