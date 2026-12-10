from django.db import models
from django.core.validators import MinValueValidator

from businesses.models import Business


class Customer(models.Model):
    business = models.ForeignKey(
        Business, on_delete=models.CASCADE, related_name="customers"
    )
    full_name = models.CharField(max_length=180)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    outstanding_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["full_name", "id"]
        indexes = [models.Index(fields=["business", "full_name"])]

    def __str__(self):
        return self.full_name
