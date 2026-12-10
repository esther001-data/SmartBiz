from rest_framework import serializers

from businesses.access import get_primary_business

from .models import Product, StockMovement


class ProductSerializer(serializers.ModelSerializer):
    stock_status = serializers.CharField(read_only=True)
    inventory_value = serializers.DecimalField(
        max_digits=20, decimal_places=2, read_only=True
    )

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "sku",
            "description",
            "category",
            "buying_price",
            "selling_price",
            "quantity",
            "minimum_stock",
            "image_url",
            "stock_status",
            "inventory_value",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_sku(self, value):
        sku = value.strip()
        business = get_primary_business(self.context["request"].user)
        queryset = Product.objects.filter(business=business, sku__iexact=sku)
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError(
                "A product with this SKU already exists in your business."
            )
        return sku


class StockMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = (
            "id",
            "product",
            "product_name",
            "product_sku",
            "movement_type",
            "quantity_change",
            "quantity_after",
            "note",
            "recorded_by",
            "created_at",
        )
        read_only_fields = fields
