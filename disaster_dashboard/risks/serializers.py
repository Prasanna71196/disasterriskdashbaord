# risks/serializers.py
from rest_framework import serializers
from .models import RiskEvent


class RiskEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiskEvent
        fields = [
            'id',
            'disaster_type',
            'name',
            'location',
            'latitude',
            'longitude',
            'timestamp',
            'risk_score',
            'severity',
            'is_active',
        ]
