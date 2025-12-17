# risks/api.py
from rest_framework.routers import DefaultRouter
from .views import RiskEventViewSet

router = DefaultRouter()
router.register(r'riskevents', RiskEventViewSet, basename='riskevent')
