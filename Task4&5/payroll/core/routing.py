from django.urls import re_path
from .consumers import DepartmentChatConsumer

# We’ll let clients connect as: ws://host/ws/chat/<employee_id>/
websocket_urlpatterns = [
    re_path(r"^ws/chat/(?P<employee_id>\d+)/$", DepartmentChatConsumer.as_asgi()),
]
