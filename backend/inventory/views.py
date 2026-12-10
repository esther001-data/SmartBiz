from django.db import transaction
from django.db.models import F
from rest_framework import filters, permissions, viewsets

from businesses.access import businesses_for_user, get_primary_business

from .models import Product, StockMovement
from .serializers import ProductSerializer, StockMovementSerializer


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "sku", "category", "description"]
    ordering_fields = ["name", "sku", "quantity", "buying_price", "selling_price"]

    def get_queryset(self):
        queryset = Product.objects.filter(business__in=businesses_for_user(self.request.user))
        category = self.request.query_params.get("category")
        status = self.request.query_params.get("status")
        if category:
            queryset = queryset.filter(category__iexact=category)
        if status == "low_stock":
            queryset = queryset.filter(quantity__gt=0, quantity__lte=F("minimum_stock"))
        elif status == "out_of_stock":
            queryset = queryset.filter(quantity=0)
        return queryset.select_related("business")

    @transaction.atomic
    def perform_create(self, serializer):
        product = serializer.save(
            business=get_primary_business(self.request.user),
            created_by=self.request.user,
        )
        if product.quantity:
            StockMovement.objects.create(
                business=product.business,
                product=product,
                product_name=product.name,
                product_sku=product.sku,
                movement_type=StockMovement.OPENING,
                quantity_change=product.quantity,
                quantity_after=product.quantity,
                note="Opening stock on product creation",
                recorded_by=self.request.user,
            )

    @transaction.atomic
    def perform_update(self, serializer):
        original = serializer.instance
        product = Product.objects.select_for_update().get(
            pk=original.pk, business__in=businesses_for_user(self.request.user)
        )
        previous_quantity = product.quantity
        serializer.instance = product
        product = serializer.save()
        delta = product.quantity - previous_quantity
        if delta:
            StockMovement.objects.create(
                business=product.business,
                product=product,
                product_name=product.name,
                product_sku=product.sku,
                movement_type=StockMovement.ADJUSTMENT,
                quantity_change=delta,
                quantity_after=product.quantity,
                note="Manual stock adjustment",
                recorded_by=self.request.user,
            )


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = StockMovementSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        queryset = StockMovement.objects.filter(
            business__in=businesses_for_user(self.request.user)
        ).select_related("product", "recorded_by")
        product_id = self.request.query_params.get("product")
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        return queryset
