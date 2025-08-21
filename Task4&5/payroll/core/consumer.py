import json
import datetime
from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings
from django.utils.timezone import now
from asgiref.sync import sync_to_async

from pymongo import MongoClient, ASCENDING
from .models import Employee

# Create a single Mongo client per worker
_mongo_client = MongoClient(settings.MONGODB_URI)
_mongo_db = _mongo_client[settings.MONGODB_DB]
_messages = _mongo_db[settings.MONGODB_COLLECTION]

# Ensure useful indexes (run once per process)
_messages.create_index([("group", ASCENDING), ("created_at", ASCENDING)])

class DepartmentChatConsumer(AsyncWebsocketConsumer):
    """
    - Each employee connects on ws://.../ws/chat/<employee_id>/
    - We look up their department and join group = str(department.pk)
    - Messages are broadcast to the group and saved to MongoDB with group as partition key
    """
    async def connect(self):
        self.employee_id = int(self.scope["url_route"]["kwargs"]["employee_id"])

        # Look up employee & determine group name (department PK)
        employee = await self._aget_employee(self.employee_id)
        if not employee:
            # Reject connection if employee not found
            await self.close(code=4404)
            return

        self.group_name = str(employee.department_id)

        # Add this socket to the department group
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        # (Optional) send a small system notification
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "chat.system",
                "event": "join",
                "message": f"Employee {employee.name} joined dept {self.group_name}",
                "employee_id": self.employee_id,
                "ts": now().isoformat(),
            },
        )

    async def disconnect(self, code):
        # Remove from the group
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        """
        Client sends: {"message": "hello"}
        We enrich + save to MongoDB, then broadcast to dept group.
        """
        try:
            payload = json.loads(text_data or "{}")
        except json.JSONDecodeError:
            return

        msg = (payload.get("message") or "").strip()
        if not msg:
            return

        doc = {
            "group": self.group_name,               # partition key
            "employee_id": self.employee_id,
            "message": msg,
            "created_at": datetime.datetime.utcnow(),
        }

        # Save to Mongo asynchronously (pymongo is sync, so offload)
        await sync_to_async(_messages.insert_one)(doc)

        # Broadcast to group
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "chat.message",
                "employee_id": self.employee_id,
                "message": msg,
                "ts": now().isoformat(),
            },
        )

    # Handlers for group events
    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "type": "message",
            "employee_id": event["employee_id"],
            "message": event["message"],
            "ts": event["ts"],
        }))

    async def chat_system(self, event):
        await self.send(text_data=json.dumps({
            "type": "system",
            "event": event.get("event"),
            "message": event.get("message"),
            "employee_id": event.get("employee_id"),
            "ts": event["ts"],
        }))

    @sync_to_async
    def _aget_employee(self, employee_id: int):
        try:
            return Employee.objects.select_related("department").get(id=employee_id)
        except Employee.DoesNotExist:
            return None
