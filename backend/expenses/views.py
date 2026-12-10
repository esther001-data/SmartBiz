from decimal import Decimal

from django.db.models import Count, DecimalField, Sum, Value
from django.db.models.functions import Coalesce
from django.utils.dateparse import parse_date
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from businesses.access import businesses_for_user, get_primary_business

from .models import Expense
from .serializers import ExpenseSerializer


class ExpenseViewSet(viewsets.ModelViewSet):
    serializer_class = ExpenseSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "description", "category"]
    ordering_fields = ["date", "amount", "title", "created_at"]

    def get_queryset(self):
        queryset = Expense.objects.filter(
            business__in=businesses_for_user(self.request.user)
        ).select_related("recorded_by")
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

    def perform_create(self, serializer):
        serializer.save(
            business=get_primary_business(self.request.user),
            recorded_by=self.request.user,
        )

    @action(detail=False, methods=["get"])
    def summary(self, request):
        queryset = self.get_queryset()
        amount_field = DecimalField(max_digits=14, decimal_places=2)
        total = queryset.aggregate(
            total=Coalesce(
                Sum("amount"),
                Value(Decimal("0.00")),
                output_field=amount_field,
            )
        )["total"]
        categories = (
            queryset.values("category")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("category")
        )
        return Response(
            {
                "total_expenses": total,
                "expense_count": queryset.count(),
                "by_category": list(categories),
            },
            status=status.HTTP_200_OK,
        )
