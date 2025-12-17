import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import RiskEvent

class RiskConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        print("WS risk_update called with", event)  # DEBUG
        await self.channel_layer.group_add("risks", self.channel_name)
        await self.accept()
        # Send current risks on connect
        risks = await self.get_current_risks()
        await self.send(text_data=json.dumps({
            'type': 'risks_update',
            'risks': risks
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("risks", self.channel_name)

    async def risk_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'risks_update',
            'risks': event['risks']
        }))

    @database_sync_to_async
    def get_current_risks(self):
        return list(RiskEvent.objects.filter(is_active=True).values(
            'id', 'name', 'disaster_type', 'location', 
            'latitude', 'longitude', 'risk_score', 'severity'
        )[:10])  # Last 10 active risks
