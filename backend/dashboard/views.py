from collections import defaultdict
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.db.models import (
    Count,
    DecimalField,
    ExpressionWrapper,
    F,
    Q,
    Sum,
    Value,
)
from django.db.models.functions import Coalesce
from django.utils import timezone
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from businesses.access import get_primary_business
from customers.models import Customer
from expenses.models import Expense
from inventory.models import Product
from sales.models import Sale, SaleItem
from sales.serializers import SaleSerializer


AMOUNT_FIELD = DecimalField(max_digits=16, decimal_places=2)
ZERO_AMOUNT = Value(Decimal("0.00"), output_field=AMOUNT_FIELD)


def total(queryset, field):
    return queryset.aggregate(
        value=Coalesce(Sum(field), ZERO_AMOUNT, output_field=AMOUNT_FIELD)
    )["value"]


def month_start(value):
    return date(value.year, value.month, 1)


def month_offset(value, offset):
    month_index = value.year * 12 + value.month - 1 + offset
    year, month = divmod(month_index, 12)
    return date(year, month + 1, 1)


def start_of_day(value, current_timezone):
    return timezone.make_aware(datetime.combine(value, time.min), current_timezone)


def new_sales_bucket():
    return {
        "sales_count": 0,
        "sales_value": Decimal("0.00"),
        "amount_paid": Decimal("0.00"),
    }


class DashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        business = get_primary_business(request.user)
        today = timezone.localdate()
        current_timezone = timezone.get_current_timezone()
        day_start = today - timedelta(days=6)
        week_start = today - timedelta(days=today.weekday())
        month_first = month_start(today)
        first_month = month_offset(today, -5)
        tomorrow_start = start_of_day(today + timedelta(days=1), current_timezone)

        sales = Sale.objects.filter(business=business)
        expenses = Expense.objects.filter(business=business)
        products = Product.objects.filter(business=business)

        financials = {
            "total_revenue": total(sales, "total_amount"),
            "total_payments_received": total(sales, "amount_paid"),
            "total_expenses": total(expenses, "amount"),
            "outstanding_customer_balances": total(
                Customer.objects.filter(business=business), "outstanding_balance"
            ),
            "total_sales": sales.count(),
            "today_sales_value": Decimal("0.00"),
            "today_payments_received": Decimal("0.00"),
            "today_expenses": total(expenses.filter(date=today), "amount"),
            "this_week_sales_value": Decimal("0.00"),
            "this_month_sales_value": Decimal("0.00"),
        }
        financials["basic_net_profit"] = (
            financials["total_revenue"] - financials["total_expenses"]
        )

        inventory_value = products.aggregate(
            value=Coalesce(
                Sum(
                    ExpressionWrapper(
                        F("buying_price") * F("quantity"),
                        output_field=AMOUNT_FIELD,
                    )
                ),
                ZERO_AMOUNT,
                output_field=AMOUNT_FIELD,
            )
        )["value"]
        low_stock = products.filter(
            quantity__gt=0, quantity__lte=F("minimum_stock")
        )
        out_of_stock = products.filter(quantity=0)
        inventory = {
            "total_products": products.count(),
            "total_stock_quantity": products.aggregate(
                value=Coalesce(Sum("quantity"), Value(0))
            )["value"],
            "low_stock_products_count": low_stock.count(),
            "out_of_stock_products_count": out_of_stock.count(),
            "inventory_value": inventory_value,
        }
        stock_alerts = list(
            products.filter(
                Q(quantity=0) | Q(quantity__lte=F("minimum_stock"))
            )
            .order_by("quantity", "name")[:6]
            .values("id", "name", "sku", "quantity", "minimum_stock")
        )
        for product in stock_alerts:
            product["status"] = (
                "out_of_stock" if product["quantity"] == 0 else "low_stock"
            )

        sales_history = sales.filter(
            created_at__gte=start_of_day(first_month, current_timezone),
            created_at__lt=tomorrow_start,
        ).values_list("created_at", "total_amount", "amount_paid")
        daily_by_date = defaultdict(new_sales_bucket)
        weekly_by_start = defaultdict(new_sales_bucket)
        monthly_sales = defaultdict(new_sales_bucket)
        for created_at, total_amount, amount_paid in sales_history:
            local_date = timezone.localtime(created_at, current_timezone).date()
            day_bucket = daily_by_date[local_date]
            week_key = local_date - timedelta(days=local_date.weekday())
            week_bucket = weekly_by_start[week_key]
            month_bucket = monthly_sales[month_start(local_date)]
            for bucket in (day_bucket, week_bucket, month_bucket):
                bucket["sales_count"] += 1
                bucket["sales_value"] += total_amount
                bucket["amount_paid"] += amount_paid

        current_day = daily_by_date[today]
        current_week = weekly_by_start[week_start]
        current_month = monthly_sales[month_first]
        financials["today_sales_value"] = current_day["sales_value"]
        financials["today_payments_received"] = current_day["amount_paid"]
        financials["this_week_sales_value"] = current_week["sales_value"]
        financials["this_month_sales_value"] = current_month["sales_value"]

        sales_trend = []
        for offset in range(7):
            day = day_start + timedelta(days=offset)
            row = daily_by_date[day]
            sales_trend.append(
                {
                    "date": day,
                    **row,
                }
            )

        weekly_sales = []
        for offset in range(3, -1, -1):
            start = week_start - timedelta(weeks=offset)
            row = weekly_by_start[start]
            weekly_sales.append(
                {
                    "week_start": start,
                    **row,
                }
            )

        month_starts = [month_offset(today, offset) for offset in range(-5, 1)]
        monthly_expenses = defaultdict(lambda: Decimal("0.00"))
        for expense_date, amount in expenses.filter(
            date__gte=first_month, date__lte=today
        ).values_list("date", "amount"):
            monthly_expenses[month_start(expense_date)] += amount
        revenue_trend = []
        expense_trend = []
        for start in month_starts:
            sales_row = monthly_sales[start]
            revenue = sales_row["sales_value"]
            expense = monthly_expenses[start]
            label = start.strftime("%b %Y")
            revenue_trend.append(
                {
                    "month": start,
                    "label": label,
                    "revenue": revenue,
                    "payments_received": sales_row["amount_paid"],
                }
            )
            expense_trend.append(
                {"month": start, "label": label, "expenses": expense}
            )

        sales_by_product = list(
            SaleItem.objects.filter(sale__business=business)
            .values("product_name", "product_sku")
            .annotate(quantity_sold=Sum("quantity"), sales_value=Sum("line_total"))
            .order_by("-sales_value", "product_name")[:5]
        )
        payment_methods = list(
            sales.values("payment_method")
            .annotate(sales_count=Count("id"), sales_value=Sum("total_amount"))
            .order_by("payment_method")
        )
        recent_sales = SaleSerializer(
            sales.select_related("customer", "recorded_by")
            .prefetch_related("items")[:5],
            many=True,
            context={"request": request},
        ).data

        return Response(
            {
                "as_of": today,
                "financials": financials,
                "inventory": inventory,
                "sales_performance": {
                    "daily": sales_trend[-1],
                    "weekly": {
                        "sales_count": current_week["sales_count"],
                        "sales_value": financials["this_week_sales_value"],
                    },
                    "monthly": {
                        "sales_count": current_month["sales_count"],
                        "sales_value": financials["this_month_sales_value"],
                    },
                },
                "sales_trend": sales_trend,
                "weekly_sales": weekly_sales,
                "revenue_trend": revenue_trend,
                "expense_trend": expense_trend,
                "sales_by_product": sales_by_product,
                "payment_method_distribution": payment_methods,
                "stock_alerts": stock_alerts,
                "recent_sales": recent_sales,
            }
        )
