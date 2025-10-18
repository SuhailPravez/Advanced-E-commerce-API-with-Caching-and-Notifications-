from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from rest_framework_simplejwt.tokens import UntypedToken
from django.contrib.auth import get_user_model

User = get_user_model()

class OrderConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        token = None
        qs = self.scope.get('query_string', b'').decode()
        if 'token=' in qs:
            token = qs.split('token=')[-1].split('&')[0]
        if not token:
            await self.close()
            return
        try:
            # validate token
            UntypedToken(token)
            from rest_framework_simplejwt.backends import TokenBackend
            tb = TokenBackend(algorithm='HS256')
            data = tb.decode(token)
            user_id = data['user_id']
            self.user = await database_sync_to_async(User.objects.get)(id=user_id)
        except Exception:
            await self.close()
            return

        self.group_name = f'user_{self.user.id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def order_status(self, event):
        await self.send_json({
            'type': 'order_status',
            'order_id': event['order_id'],
            'status': event['status'],
        })
