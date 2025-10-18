from rest_framework import viewsets, permissions
from .models import Order
from .serializers import OrderSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items__product')

    def perform_create(self, serializer):
        order = serializer.save()
        # notify user via channels
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(f'user_{order.user.id}', {
            'type': 'order.status',
            'order_id': order.id,
            'status': order.status,
        })

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def set_status(self, request, pk=None):
        order = self.get_object()
        status = request.data.get('status')
        from .models import Order as OrderModel
        if status not in dict(OrderModel.STATUS_CHOICES):
            return Response({'detail': 'Invalid status'}, status=400)
        order.status = status
        order.save()
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(f'user_{order.user.id}', {
            'type': 'order.status',
            'order_id': order.id,
            'status': order.status,
        })
        return Response({'status': 'ok', 'order_id': order.id, 'new_status': order.status})
