from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import risks.urls

application = ProtocolTypeRouter({
    "websocket": AuthMiddlewareStack(
        URLRouter(risks.urls.websocket_urlpatterns)
    ),
})
