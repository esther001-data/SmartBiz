from django.db import transaction
from django.utils.dateparse import parse_date
from rest_framework import filters, mixins, permissions, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from businesses.access import businesses_for_user, get_primary_business

from .models import Purchase, Supplier
from .serializers import (
    PurchaseCreateSerializer,
    PurchaseSerializer,
    SupplierSerializer,
)


class SupplierViewSet(viewsets.ModelViewSet):
    serializer_class = SupplierSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "contact_person", "phone", "email"]
    ordering_fields = ["name", "created_at", "outstanding_balance"]

    def get_queryset(self):
        return Supplier.objects.filter(
            business__in=businesses_for_user(self.request.user)
        )

    def perform_create(self, serializer):
        serializer.save(business=get_primary_business(self.request.user))


class PurchaseViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = PurchaseSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ["date", "total_amount", "created_at"]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        queryset = Purchase.objects.filter(
            business__in=businesses_for_user(self.request.user)
        ).select_related("supplier", "recorded_by").prefetch_related("items")
        supplier_id = self.request.query_params.get("supplier")
        if supplier_id:
            queryset = queryset.filter(supplier_id=supplier_id)
        start_date = self.request.query_params.get("start_date")
        end_date = self.request.query_params.get("end_date")
        start = parse_date(start_date) if start_date else None
        end = parse_date(end_date) if end_date else None
        if start_date and start is None:
            raise ValidationError({"start_date": "Use the YYYY-MM-DD date format."})
        if end_date and end is None:
            raise ValidationError({"end_date": "Use the YYYY-MM-DD date format."})
        if start and end and start > end:
            raise ValidationError(
                {"end_date": "End date must be on or after start date."}
            )
        if start:
            queryset = queryset.filter(date__gte=start)
        if end:
            queryset = queryset.filter(date__lte=end)
        return queryset

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        business = get_primary_business(request.user)
        serializer = PurchaseCreateSerializer(
            data=request.data,
            context={"request": request, "business": business},
        )
        serializer.is_valid(raise_exception=True)
        purchase = serializer.save()
        response_serializer = PurchaseSerializer(
            purchase, context={"request": request}
        )
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
