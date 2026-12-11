from django.db import transaction
from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import Business, BusinessMembership
from .serializers import BusinessSerializer


class BusinessViewSet(viewsets.ModelViewSet):
    serializer_class = BusinessSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def get_queryset(self):
        return Business.objects.filter(memberships__user=self.request.user).distinct()

    @transaction.atomic
    def perform_create(self, serializer):
        if self.request.user.is_staff or self.request.user.is_superuser:
            raise PermissionDenied(
                "Administrator accounts cannot create business workspaces. "
                "Use the administrator panel instead."
            )
        if BusinessMembership.objects.filter(user=self.request.user).exists():
            raise ValidationError(
                {"detail": "You already belong to a business. Multiple businesses per user are not enabled yet."}
            )
        business = serializer.save()
        BusinessMembership.objects.create(
            business=business,
            user=self.request.user,
            role=BusinessMembership.OWNER,
        )
