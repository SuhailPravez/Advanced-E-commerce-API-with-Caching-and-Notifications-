from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from django.core.cache import cache
from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer
from rest_framework.response import Response

CACHE_TIMEOUT = 60 * 60  # 1 hour

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]

    def list(self, request, *args, **kwargs):
        key = 'categories_all'
        data = cache.get(key)
        if not data:
            qs = self.get_queryset()
            serializer = self.get_serializer(qs, many=True)
            data = serializer.data
            cache.set(key, data, CACHE_TIMEOUT)
        return Response(data)

    def perform_create(self, serializer):
        serializer.save()
        cache.delete('categories_all')

    def perform_update(self, serializer):
        serializer.save()
        cache.delete('categories_all')

    def perform_destroy(self, instance):
        instance.delete()
        cache.delete('categories_all')


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('category').all()
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = ['category',]
    search_fields = ['name', 'description']
    ordering_fields = ['price', 'stock']

    def list(self, request, *args, **kwargs):
        key = f"products_{request.get_full_path()}"
        data = cache.get(key)
        if not data:
            qs = self.filter_queryset(self.get_queryset())
            page = self.paginate_queryset(qs)
            serializer = self.get_serializer(page, many=True)
            data = serializer.data
            cache.set(key, data, CACHE_TIMEOUT)
        return Response(data)

    def perform_create(self, serializer):
        serializer.save()
        cache.clear()

    def perform_update(self, serializer):
        serializer.save()
        cache.clear()

    def perform_destroy(self, instance):
        instance.delete()
        cache.clear()
