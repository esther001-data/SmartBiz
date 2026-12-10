from django.conf import settings
from django.db import models


class Business(models.Model):
    name = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    industry = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.CharField(max_length=255, blank=True)
    logo = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="BusinessMembership",
        related_name="businesses",
    )

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return self.name


class BusinessMembership(models.Model):
    OWNER = "owner"
    STAFF = "staff"
    ROLE_CHOICES = [(OWNER, "Owner"), (STAFF, "Staff")]

    business = models.ForeignKey(
        Business, on_delete=models.CASCADE, related_name="memberships"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships"
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=OWNER)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["business", "user"], name="unique_business_member"
            )
        ]
        indexes = [models.Index(fields=["user", "business"])]
