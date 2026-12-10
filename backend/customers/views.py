from rest_framework import filters, permissions, viewsets

from businesses.access import businesses_for_user, get_primary_business

from .models import Customer
from .serializers import CustomerSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["full_name", "phone", "email"]
    ordering_fields = ["full_name", "created_at", "outstanding_balance"]

    def get_queryset(self):
        return Customer.objects.filter(
            business__in=businesses_for_user(self.request.user)
        ).select_related("business")

    def perform_create(self, serializer):
        serializer.save(business=get_primary_business(self.request.user))
