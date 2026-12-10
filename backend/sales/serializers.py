from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from customers.models import Customer
from inventory.models import Product, StockMovement

from .models import Sale, SaleItem


def validate_payment_details(payment_method, amount_paid, total_amount, customer):
    if amount_paid > total_amount:
        raise serializers.ValidationError(
            {"amount_paid": "The amount paid cannot exceed the sale total."}
        )
    if payment_method == Sale.CREDIT:
        if amount_paid >= total_amount:
            raise serializers.ValidationError(
                {"amount_paid": "A credit sale must have an outstanding balance."}
            )
        if customer is None:
            raise serializers.ValidationError(
                {"customer_id": "A customer is required for a credit sale."}
            )
    elif amount_paid != total_amount:
        raise serializers.ValidationError(
            {
                "amount_paid": (
                    "Cash and manual M-Pesa sales must record payment of the full total."
                )
            }
        )


class SaleItemInputSerializer(serializers.Serializer):
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.none(), source="product"
    )
    quantity = serializers.IntegerField(min_value=1)


class SaleCreateSerializer(serializers.Serializer):
    customer_id = serializers.PrimaryKeyRelatedField(
        queryset=Customer.objects.none(),
        source="customer",
        required=False,
        allow_null=True,
    )
    items = SaleItemInputSerializer(many=True, allow_empty=False)
    payment_method = serializers.ChoiceField(choices=Sale.PAYMENT_METHODS)
    amount_paid = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
        default=Decimal("0.00"),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        business = self.context.get("business")
        if business is not None:
            self.fields["customer_id"].queryset = Customer.objects.filter(
                business=business
            )
            self.fields["items"].child.fields["product_id"].queryset = (
                Product.objects.filter(business=business)
            )

    def validate(self, attrs):
        items = attrs["items"]
        product_ids = [item["product"].pk for item in items]
        if len(product_ids) != len(set(product_ids)):
            raise serializers.ValidationError(
                {"items": "Each product may appear only once in a sale."}
            )

        total_amount = sum(
            (item["product"].selling_price * item["quantity"] for item in items),
            Decimal("0.00"),
        )
        amount_paid = attrs.get("amount_paid", Decimal("0.00"))
        payment_method = attrs["payment_method"]
        customer = attrs.get("customer")
        validate_payment_details(payment_method, amount_paid, total_amount, customer)
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        business = self.context["business"]
        user = self.context["request"].user
        items = validated_data.pop("items")
        customer = validated_data.pop("customer", None)
        payment_method = validated_data["payment_method"]
        amount_paid = validated_data["amount_paid"]

        if customer is not None:
            customer = Customer.objects.select_for_update().get(
                pk=customer.pk, business=business
            )

        product_ids = [item["product"].pk for item in items]
        locked_products = list(
            Product.objects.select_for_update()
            .filter(business=business, pk__in=product_ids)
            .order_by("pk")
        )
        products_by_id = {product.pk: product for product in locked_products}
        if len(products_by_id) != len(product_ids):
            raise serializers.ValidationError(
                {"items": "One or more products are no longer available."}
            )

        for item in items:
            product = products_by_id[item["product"].pk]
            quantity = item["quantity"]
            if product.quantity < quantity:
                raise serializers.ValidationError(
                    {
                        "items": (
                            f"Insufficient stock for {product.name}. "
                            f"Available: {product.quantity}; requested: {quantity}."
                        )
                    }
                )

        total_amount = sum(
            (
                products_by_id[item["product"].pk].selling_price
                * item["quantity"]
                for item in items
            ),
            Decimal("0.00"),
        )
        validate_payment_details(payment_method, amount_paid, total_amount, customer)
        balance_due = total_amount - amount_paid
        sale = Sale.objects.create(
            business=business,
            customer=customer,
            customer_name=customer.full_name if customer else "Walk-in",
            recorded_by=user,
            total_amount=total_amount,
            amount_paid=amount_paid,
            payment_method=payment_method,
            payment_status=(
                Sale.PAID
                if balance_due == 0
                else Sale.PARTIALLY_PAID
                if amount_paid > 0
                else Sale.UNPAID
            ),
        )

        for item in items:
            product = products_by_id[item["product"].pk]
            quantity = item["quantity"]
            product.quantity -= quantity
            product.save(update_fields=["quantity", "updated_at"])
            line_total = product.selling_price * quantity
            SaleItem.objects.create(
                sale=sale,
                product=product,
                product_name=product.name,
                product_sku=product.sku,
                quantity=quantity,
                unit_price=product.selling_price,
                line_total=line_total,
            )
            StockMovement.objects.create(
                business=business,
                product=product,
                product_name=product.name,
                product_sku=product.sku,
                movement_type=StockMovement.SALE,
                quantity_change=-quantity,
                quantity_after=product.quantity,
                note=f"Sale {sale.sale_number}",
                recorded_by=user,
            )

        if balance_due > 0:
            customer.outstanding_balance += balance_due
            customer.save(update_fields=["outstanding_balance", "updated_at"])
        return sale


class SaleItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(read_only=True, allow_null=True)

    class Meta:
        model = SaleItem
        fields = (
            "id",
            "product_id",
            "product_name",
            "product_sku",
            "quantity",
            "unit_price",
            "line_total",
        )


class SaleSerializer(serializers.ModelSerializer):
    customer_id = serializers.IntegerField(read_only=True, allow_null=True)
    balance_due = serializers.DecimalField(
        max_digits=14, decimal_places=2, read_only=True
    )
    items = SaleItemSerializer(many=True, read_only=True)

    class Meta:
        model = Sale
        fields = (
            "id",
            "sale_number",
            "customer_id",
            "customer_name",
            "items",
            "total_amount",
            "amount_paid",
            "balance_due",
            "payment_method",
            "payment_status",
            "created_at",
        )
        read_only_fields = fields
