from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from inventory.models import Product, StockMovement

from .models import Purchase, PurchaseItem, Supplier


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = (
            "id",
            "name",
            "contact_person",
            "phone",
            "email",
            "address",
            "notes",
            "outstanding_balance",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "outstanding_balance",
            "created_at",
            "updated_at",
        )


class PurchaseItemInputSerializer(serializers.Serializer):
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.none(), source="product"
    )
    quantity = serializers.IntegerField(min_value=1)
    unit_cost = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )


class PurchaseCreateSerializer(serializers.Serializer):
    supplier_id = serializers.PrimaryKeyRelatedField(
        queryset=Supplier.objects.none(), source="supplier"
    )
    items = PurchaseItemInputSerializer(many=True, allow_empty=False)
    amount_paid = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
        default=Decimal("0.00"),
    )
    payment_method = serializers.ChoiceField(choices=Purchase.PAYMENT_METHODS)
    date = serializers.DateField(required=False, default=timezone.localdate)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        business = self.context.get("business")
        if business is not None:
            self.fields["supplier_id"].queryset = Supplier.objects.filter(
                business=business
            )
            self.fields["items"].child.fields["product_id"].queryset = (
                Product.objects.filter(business=business)
            )

    def validate(self, attrs):
        product_ids = [item["product"].pk for item in attrs["items"]]
        if len(product_ids) != len(set(product_ids)):
            raise serializers.ValidationError(
                {"items": "Each product may appear only once in a purchase."}
            )
        total_amount = sum(
            (item["unit_cost"] * item["quantity"] for item in attrs["items"]),
            Decimal("0.00"),
        )
        amount_paid = attrs.get("amount_paid", Decimal("0.00"))
        if amount_paid > total_amount:
            raise serializers.ValidationError(
                {"amount_paid": "The amount paid cannot exceed the purchase total."}
            )
        if (
            attrs["payment_method"] == Purchase.CREDIT
            and amount_paid >= total_amount
        ):
            raise serializers.ValidationError(
                {"amount_paid": "A credit purchase must have an outstanding balance."}
            )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        business = self.context["business"]
        user = self.context["request"].user
        items = validated_data.pop("items")
        supplier = Supplier.objects.select_for_update().filter(
            pk=validated_data.pop("supplier").pk,
            business=business,
        ).first()
        if supplier is None:
            raise serializers.ValidationError(
                {"supplier_id": "The supplier is no longer available."}
            )
        product_ids = [item["product"].pk for item in items]
        products = list(
            Product.objects.select_for_update()
            .filter(business=business, pk__in=product_ids)
            .order_by("pk")
        )
        products_by_id = {product.pk: product for product in products}
        if len(products_by_id) != len(product_ids):
            raise serializers.ValidationError(
                {"items": "One or more products are no longer available."}
            )

        total_amount = sum(
            (item["unit_cost"] * item["quantity"] for item in items),
            Decimal("0.00"),
        )
        amount_paid = validated_data["amount_paid"]
        if amount_paid > total_amount:
            raise serializers.ValidationError(
                {"amount_paid": "The amount paid cannot exceed the purchase total."}
            )
        balance_due = total_amount - amount_paid
        purchase = Purchase.objects.create(
            business=business,
            supplier=supplier,
            recorded_by=user,
            total_amount=total_amount,
            amount_paid=amount_paid,
            payment_method=validated_data["payment_method"],
            payment_status=(
                Purchase.PAID
                if balance_due == 0
                else Purchase.PARTIALLY_PAID
                if amount_paid > 0
                else Purchase.UNPAID
            ),
            date=validated_data["date"],
        )

        for item in items:
            product = products_by_id[item["product"].pk]
            quantity = item["quantity"]
            unit_cost = item["unit_cost"]
            product.quantity += quantity
            product.buying_price = unit_cost
            product.save(update_fields=["quantity", "buying_price", "updated_at"])
            line_total = unit_cost * quantity
            PurchaseItem.objects.create(
                purchase=purchase,
                product=product,
                product_name=product.name,
                product_sku=product.sku,
                quantity=quantity,
                unit_cost=unit_cost,
                line_total=line_total,
            )
            StockMovement.objects.create(
                business=business,
                product=product,
                product_name=product.name,
                product_sku=product.sku,
                movement_type=StockMovement.PURCHASE,
                quantity_change=quantity,
                quantity_after=product.quantity,
                note=f"Purchase {purchase.purchase_number}",
                recorded_by=user,
            )

        if balance_due > 0:
            supplier.outstanding_balance += balance_due
            supplier.save(update_fields=["outstanding_balance", "updated_at"])
        return purchase


class PurchaseItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(read_only=True, allow_null=True)

    class Meta:
        model = PurchaseItem
        fields = (
            "id",
            "product_id",
            "product_name",
            "product_sku",
            "quantity",
            "unit_cost",
            "line_total",
        )


class PurchaseSerializer(serializers.ModelSerializer):
    supplier_id = serializers.IntegerField(read_only=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    balance_due = serializers.DecimalField(
        max_digits=14, decimal_places=2, read_only=True
    )
    items = PurchaseItemSerializer(many=True, read_only=True)

    class Meta:
        model = Purchase
        fields = (
            "id",
            "purchase_number",
            "supplier_id",
            "supplier_name",
            "items",
            "total_amount",
            "amount_paid",
            "balance_due",
            "payment_method",
            "payment_status",
            "date",
            "created_at",
        )
        read_only_fields = fields
