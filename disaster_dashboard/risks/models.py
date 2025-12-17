# risks/models.py
import random

from django.db import models
from django.utils import timezone


class DisasterType(models.TextChoices):
    EARTHQUAKE = 'EQ', 'Earthquake'
    FLOOD = 'FL', 'Flood'
    FIRE = 'FR', 'Wildfire'
    CYCLONE = 'CY', 'Cyclone'


class RiskEvent(models.Model):
    disaster_type = models.CharField(max_length=2, choices=DisasterType.choices)
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=100)  # "Mumbai, India"
    latitude = models.FloatField()
    longitude = models.FloatField()
    risk_score = models.FloatField(default=0.0)  # 0-100
    severity = models.CharField(max_length=20, default='LOW')
    timestamp = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.name} - Risk: {self.risk_score:.1f}"

    def predict_risk_score(self):
        """ML-based risk prediction (simple heuristic)."""
        base_score = {
            'EQ': 70, 'FL': 60, 'FR': 80, 'CY': 90
        }.get(self.disaster_type, 50)

        # Simple ML-like factors
        lat_factor = abs(self.latitude - 28.6139) * 10  # Distance from Delhi
        lon_factor = abs(self.longitude - 77.2090) * 10
        time_factor = 20 if self.timestamp.hour > 18 else 10  # Night higher risk

        score = base_score + lat_factor + time_factor + random.uniform(-15, 15)
        return min(100, max(0, score))
