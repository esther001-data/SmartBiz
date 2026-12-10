import uuid

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from businesses.models import Business
from customers.models import Customer
from inventory.models import Product


def generate_sale_number():
    return f"SB-{timezone.localdate():%Y%m%d}-{uuid.uuid4().hex[:8].upper()}"


class Sale(models.Model):
    CASH = "cash"
    MPESA_MANUAL = "mpesa_manual"
    CREDIT = "credit"
    PAYMENT_METHODS = [
        (CASH, "Cash"),
        (MPESA_MANUAL, "M-Pesa (manual)"),
        (CREDIT, "Credit"),
    ]

    PAID = "paid"
    PARTIALLY_PAID = "partially_paid"
    UNPAID = "unpaid"
    PAYMENT_STATUSES = [
        (PAID, "Paid"),
        (PARTIALLY_PAID, "Partially paid"),
        (UNPAID, "Unpaid"),
    ]

    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="sales")
    sale_number = models.CharField(
        max_length=24, unique=True, default=generate_sale_number
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        related_name="sales",
        null=True,
        blank=True,
    )
    customer_name = models.CharField(max_length=180, blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    total_amount = models.DecimalField(
        max_digits=14, decimal_places=2, validators=[MinValueValidator(0)]
    )
    amount_paid = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )
    payment_method = models.CharField(max_length=16, choices=PAYMENT_METHODS)
    payment_status = models.CharField(max_length=16, choices=PAYMENT_STATUSES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["business", "created_at"])]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount_paid__lte=models.F("total_amount")),
                name="sale_paid_amount_not_over_total",
            )
        ]

    @property
    def balance_due(self):
        return self.total_amount - self.amount_paid

    def __str__(self):
        return self.sale_number


class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        related_name="sale_items",
        null=True,
        blank=True,
    )
    product_name = models.CharField(max_length=180)
    product_sku = models.CharField(max_length=80)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    line_total = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"
