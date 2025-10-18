from rest_framework import serializers
from .models import Order, OrderItem
from products.serializers import ProductSerializer
from products.models import Product

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), source='product', write_only=True)

    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'product_id', 'quantity', 'price')

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    status = serializers.CharField(read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'user', 'items', 'total_price', 'status', 'created_at')
        read_only_fields = ('user', 'total_price', 'status', 'created_at')

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        user = self.context['request'].user
        order = Order.objects.create(user=user)
        total = 0
        for item in items_data:
            product = item['product']
            qty = item.get('quantity', 1)
            if product.stock < qty:
                raise serializers.ValidationError(f"Product {product.name} does not have enough stock")
            product.stock -= qty
            product.save()
            price = product.price * qty
            OrderItem.objects.create(order=order, product=product, quantity=qty, price=product.price)
            total += price
        order.total_price = total
        order.save()
        return order
