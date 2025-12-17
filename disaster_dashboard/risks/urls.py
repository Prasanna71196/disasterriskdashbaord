# risks/urls.py
from django.urls import path, re_path, include
from .api import router
from . import views

app_name = 'risks'

urlpatterns = [
    # REST API
    path('', include(router.urls)),
    # Dashboard page
    path('dashboard/', views.dashboard, name='dashboard'),
]

websocket_urlpatterns = [
    re_path(r'^ws/risks/$', views.RiskConsumer.as_asgi()),
]
