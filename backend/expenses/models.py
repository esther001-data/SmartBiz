from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from businesses.models import Business


class Expense(models.Model):
    CATEGORIES = [
        ("rent", "Rent"),
        ("salaries", "Salaries"),
        ("transport", "Transport"),
        ("electricity", "Electricity"),
        ("water", "Water"),
        ("internet", "Internet"),
        ("stock_purchases", "Stock purchases"),
        ("maintenance", "Maintenance"),
        ("other", "Other expenses"),
    ]
    PAYMENT_METHODS = [
        ("cash", "Cash"),
        ("mpesa_manual", "M-Pesa (manual)"),
        ("bank_transfer", "Bank transfer"),
        ("other", "Other"),
    ]

    business = models.ForeignKey(
        Business, on_delete=models.CASCADE, related_name="expenses"
    )
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=24, choices=CATEGORIES)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    payment_method = models.CharField(
        max_length=20, choices=PAYMENT_METHODS, default="cash"
    )
    date = models.DateField(default=timezone.localdate)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="recorded_expenses",
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [
            models.Index(fields=["business", "date"]),
            models.Index(fields=["business", "category"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.amount})"
