from collections import defaultdict
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.db.models import Count, DecimalField, Sum, Value
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework import permissions
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from businesses.access import get_primary_business
from customers.models import Customer
from expenses.models import Expense
from sales.models import Sale, SaleItem


AMOUNT_FIELD = DecimalField(max_digits=16, decimal_places=2)
ZERO_AMOUNT = Value(Decimal("0.00"), output_field=AMOUNT_FIELD)


def start_of_day(value, current_timezone):
    return timezone.make_aware(datetime.combine(value, time.min), current_timezone)


def month_key(value):
    return (value.year, value.month)


def new_bucket():
    return {
        "sales_count": 0,
        "revenue": Decimal("0.00"),
        "payments_received": Decimal("0.00"),
    }


class ReportsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        start_raw = request.query_params.get("start_date")
        end_raw = request.query_params.get("end_date")
        start_date = parse_date(start_raw) if start_raw else None
        end_date = parse_date(end_raw) if end_raw else None
        if start_raw and start_date is None:
            raise ValidationError({"start_date": "Use the YYYY-MM-DD date format."})
        if end_raw and end_date is None:
            raise ValidationError({"end_date": "Use the YYYY-MM-DD date format."})
        if start_date and end_date and start_date > end_date:
            raise ValidationError(
                {"end_date": "End date must be on or after start date."}
            )

        business = get_primary_business(request.user)
        current_timezone = timezone.get_current_timezone()
        sales = Sale.objects.filter(business=business)
        expenses = Expense.objects.filter(business=business)
        if start_date:
            sales = sales.filter(
                created_at__gte=start_of_day(start_date, current_timezone)
            )
            expenses = expenses.filter(date__gte=start_date)
        if end_date:
            sales = sales.filter(
                created_at__lt=start_of_day(
                    end_date + timedelta(days=1), current_timezone
                )
            )
            expenses = expenses.filter(date__lte=end_date)

        total_revenue = sales.aggregate(
            value=Coalesce(
                Sum("total_amount"), ZERO_AMOUNT, output_field=AMOUNT_FIELD
            )
        )["value"]
        payments_received = sales.aggregate(
            value=Coalesce(Sum("amount_paid"), ZERO_AMOUNT, output_field=AMOUNT_FIELD)
        )["value"]
        total_expenses = expenses.aggregate(
            value=Coalesce(Sum("amount"), ZERO_AMOUNT, output_field=AMOUNT_FIELD)
        )["value"]
        receivables = Customer.objects.filter(business=business).aggregate(
            value=Coalesce(
                Sum("outstanding_balance"), ZERO_AMOUNT, output_field=AMOUNT_FIELD
            )
        )["value"]

        day_buckets = defaultdict(new_bucket)
        week_buckets = defaultdict(new_bucket)
        month_buckets = defaultdict(new_bucket)
        sales_rows = sales.values_list(
            "created_at", "total_amount", "amount_paid"
        )
        for created_at, revenue, paid in sales_rows:
            local_date = timezone.localtime(created_at, current_timezone).date()
            week_start = local_date - timedelta(days=local_date.weekday())
            for bucket in (
                day_buckets[local_date],
                week_buckets[week_start],
                month_buckets[month_key(local_date)],
            ):
                bucket["sales_count"] += 1
                bucket["revenue"] += revenue
                bucket["payments_received"] += paid

        daily_sales = [
            {"date": day, **values}
            for day, values in sorted(day_buckets.items())
        ]
        weekly_sales = [
            {"week_start": week, **values}
            for week, values in sorted(week_buckets.items())
        ]
        monthly_sales = [
            {
                "month": f"{year:04d}-{month:02d}-01",
                "label": datetime(year, month, 1).strftime("%b %Y"),
                **values,
            }
            for (year, month), values in sorted(month_buckets.items())
        ]

        payment_summary = list(
            sales.values("payment_method")
            .annotate(
                sales_count=Count("id"),
                sales_value=Sum("total_amount"),
                payments_received=Sum("amount_paid"),
            )
            .order_by("payment_method")
        )
        expense_by_category = list(
            expenses.values("category")
            .annotate(total=Sum("amount"), expense_count=Count("id"))
            .order_by("category")
        )
        product_sales = list(
            SaleItem.objects.filter(sale__in=sales)
            .values("product_name", "product_sku")
            .annotate(
                quantity_sold=Sum("quantity"),
                sales_value=Sum("line_total"),
            )
            .order_by("-sales_value", "product_name")
        )

        return Response(
            {
                "start_date": start_date,
                "end_date": end_date,
                "summary": {
                    "sales_count": sales.count(),
                    "revenue": total_revenue,
                    "payments_received": payments_received,
                    "expenses": total_expenses,
                    "basic_net_profit": total_revenue - total_expenses,
                    "outstanding_customer_balances": receivables,
                },
                "daily_sales": daily_sales,
                "weekly_sales": weekly_sales,
                "monthly_sales": monthly_sales,
                "payment_summary": payment_summary,
                "expense_by_category": expense_by_category,
                "product_sales": product_sales,
            }
        )
