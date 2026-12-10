from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from businesses.models import Business


class Product(models.Model):
    business = models.ForeignKey(
        Business, on_delete=models.CASCADE, related_name="products"
    )
    name = models.CharField(max_length=180)
    sku = models.CharField(max_length=80)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)
    buying_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    selling_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    quantity = models.PositiveIntegerField(default=0)
    minimum_stock = models.PositiveIntegerField(default=0)
    image_url = models.URLField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["business", "sku"], name="unique_product_sku_per_business"
            )
        ]
        indexes = [
            models.Index(fields=["business", "category"]),
            models.Index(fields=["business", "quantity"]),
        ]

    @property
    def stock_status(self):
        if self.quantity == 0:
            return "out_of_stock"
        if self.quantity <= self.minimum_stock:
            return "low_stock"
        return "in_stock"

    @property
    def inventory_value(self):
        return self.buying_price * self.quantity

    def __str__(self):
        return f"{self.name} ({self.sku})"


class StockMovement(models.Model):
    OPENING = "opening"
    ADJUSTMENT = "adjustment"
    SALE = "sale"
    PURCHASE = "purchase"
    MOVEMENT_TYPES = [
        (OPENING, "Opening stock"),
        (ADJUSTMENT, "Manual adjustment"),
        (SALE, "Sale"),
        (PURCHASE, "Supplier purchase"),
    ]

    business = models.ForeignKey(
        Business, on_delete=models.CASCADE, related_name="stock_movements"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        related_name="stock_movements",
        null=True,
        blank=True,
    )
    product_name = models.CharField(max_length=180)
    product_sku = models.CharField(max_length=80)
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    quantity_change = models.IntegerField()
    quantity_after = models.PositiveIntegerField()
    note = models.CharField(max_length=255, blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["business", "created_at"])]

    def __str__(self):
        return f"{self.product_name}: {self.quantity_change:+d}"
