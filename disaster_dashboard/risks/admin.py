from django.contrib import admin

from django.contrib import admin
from .models import RiskEvent

@admin.register(RiskEvent)
class RiskEventAdmin(admin.ModelAdmin):
    list_display = ['name', 'disaster_type', 'location', 'risk_score', 'severity', 'timestamp', 'is_active']
    list_filter = ['disaster_type', 'severity', 'is_active']
    search_fields = ['name', 'location']
    readonly_fields = ['timestamp']

