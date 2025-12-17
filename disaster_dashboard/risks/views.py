# risks/views.py
import random
import json
from datetime import timedelta

from django.shortcuts import render
from django.utils import timezone

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from .models import RiskEvent
from .serializers import RiskEventSerializer
from .utils import fetch_usgs_earthquakes

from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async


class RiskEventViewSet(viewsets.ModelViewSet):
    queryset = RiskEvent.objects.filter(is_active=True).order_by('-timestamp')
    serializer_class = RiskEventSerializer

    @action(detail=False, methods=['post'])
    def simulate_risk(self, request):
        """Simulate a synthetic disaster event around India."""
        event = RiskEvent.objects.create(
            disaster_type=random.choice(['EQ', 'FL', 'FR', 'CY']),
            name=(
                f"{random.choice(['Mumbai', 'Delhi', 'Chennai', 'Bangalore'])} "
                f"{random.choice(['Earthquake', 'Flood', 'Wildfire', 'Cyclone'])} Alert"
            ),
            location=random.choice([
                'Mumbai, MH',
                'Delhi, DL',
                'Chennai, TN',
                'Bangalore, KA',
            ]),
            latitude=19.0760 + random.uniform(-2, 2),
            longitude=72.8777 + random.uniform(-2, 2),
            timestamp=timezone.now() - timedelta(minutes=random.randint(0, 60)),
            risk_score=0,
        )

        # Simple risk score + severity
        event.risk_score = random.uniform(30, 95)
        if event.risk_score >= 80:
            event.severity = 'CRITICAL'
        elif event.risk_score >= 60:
            event.severity = 'HIGH'
        elif event.risk_score >= 30:
            event.severity = 'MEDIUM'
        else:
            event.severity = 'LOW'
        event.save()

        self._broadcast_latest()

        return Response({
            'status': 'risk_simulated',
            'id': event.id,
            'ml_risk_score': event.risk_score,
            'severity': event.severity,
        })

    @action(detail=False, methods=['post'])
    def import_usgs(self, request):
        """Import recent earthquakes from USGS and broadcast."""
        quakes = fetch_usgs_earthquakes()[:5]
        created_ids = []

        for q in quakes:
            mag = q.get("magnitude") or 0
            lat = q.get("latitude")
            lon = q.get("longitude")
            if lat is None or lon is None:
                continue

            risk_score = min(100, max(0, mag * 10))

            event = RiskEvent.objects.create(
                disaster_type='EQ',
                name=q.get("place", "Unknown"),
                location=q.get("place", "Unknown"),
                latitude=lat,
                longitude=lon,
                timestamp=timezone.now(),
                risk_score=risk_score,
                severity='HIGH' if mag >= 5 else 'MEDIUM',
            )
            created_ids.append(event.id)

        self._broadcast_latest()

        return Response({
            "status": "usgs_imported",
            "created": created_ids,
        })

    def _broadcast_latest(self):
        """Send latest active risks to all WebSocket clients."""
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            "risks",
            {
                "type": "risk_update",
                "risks": list(
                    RiskEvent.objects.filter(is_active=True).values(
                        'id',
                        'name',
                        'disaster_type',
                        'location',
                        'latitude',
                        'longitude',
                        'risk_score',
                        'severity',
                    )[:20]
                ),
            },
        )


def dashboard(request):
    risks = RiskEvent.objects.filter(is_active=True)[:20]
    return render(request, 'dashboard.html', {'risks': risks})


class RiskConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("risks", self.channel_name)
        await self.accept()
        risks = await self.get_current_risks()
        await self.send(text_data=json.dumps({
            'type': 'risks_update',
            'risks': risks,
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("risks", self.channel_name)

    async def risk_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'risks_update',
            'risks': event['risks'],
        }))

    @database_sync_to_async
    def get_current_risks(self):
        return list(
            RiskEvent.objects.filter(is_active=True).values(
                'id',
                'name',
                'disaster_type',
                'location',
                'latitude',
                'longitude',
                'risk_score',
                'severity',
            )[:10]
        )
