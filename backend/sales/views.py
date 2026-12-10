from django.db import transaction
from rest_framework import filters, mixins, permissions, status, viewsets
from rest_framework.response import Response

from businesses.access import businesses_for_user, get_primary_business

from .models import Sale
from .serializers import SaleCreateSerializer, SaleSerializer


class SaleViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = SaleSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ["created_at", "total_amount", "payment_status"]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        queryset = Sale.objects.filter(
            business__in=businesses_for_user(self.request.user)
        ).select_related("customer", "recorded_by").prefetch_related("items")
        customer_id = self.request.query_params.get("customer")
        if customer_id:
            queryset = queryset.filter(customer_id=customer_id)
        start_date = self.request.query_params.get("start_date")
        end_date = self.request.query_params.get("end_date")
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)
        return queryset

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        business = get_primary_business(request.user)
        serializer = SaleCreateSerializer(
            data=request.data,
            context={"request": request, "business": business},
        )
        serializer.is_valid(raise_exception=True)
        sale = serializer.save()
        response_serializer = SaleSerializer(sale, context={"request": request})
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
