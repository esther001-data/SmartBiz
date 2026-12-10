from decimal import Decimal

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from customers.models import Customer
from expenses.models import Expense
from inventory.models import Product
from sales.models import Sale, SaleItem


class DashboardTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="dashboard-owner", password="safe-password"
        )
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/businesses/", {"name": "Dashboard Shop"}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.business_id = response.data["id"]

    def test_dashboard_aggregates_real_sales_expenses_receivables_and_stock(self):
        customer = Customer.objects.create(
            business_id=self.business_id,
            full_name="Credit Customer",
            outstanding_balance=Decimal("60.00"),
        )
        product = Product.objects.create(
            business_id=self.business_id,
            name="Coffee",
            sku="COFFEE-01",
            buying_price=Decimal("20.00"),
            selling_price=Decimal("50.00"),
            quantity=3,
            minimum_stock=4,
        )
        sale = Sale.objects.create(
            business_id=self.business_id,
            customer=customer,
            customer_name=customer.full_name,
            recorded_by=self.user,
            total_amount=Decimal("100.00"),
            amount_paid=Decimal("40.00"),
            payment_method=Sale.CREDIT,
            payment_status=Sale.PARTIALLY_PAID,
        )
        SaleItem.objects.create(
            sale=sale,
            product=product,
            product_name=product.name,
            product_sku=product.sku,
            quantity=2,
            unit_price=Decimal("50.00"),
            line_total=Decimal("100.00"),
        )
        Expense.objects.create(
            business_id=self.business_id,
            title="Electricity",
            category="electricity",
            amount=Decimal("20.00"),
            date=timezone.localdate(),
            recorded_by=self.user,
        )

        response = self.client.get("/api/dashboard/")

        self.assertEqual(response.status_code, 200)
        financials = response.data["financials"]
        self.assertEqual(financials["total_revenue"], Decimal("100.00"))
        self.assertEqual(financials["total_payments_received"], Decimal("40.00"))
        self.assertEqual(financials["total_expenses"], Decimal("20.00"))
        self.assertEqual(financials["basic_net_profit"], Decimal("80.00"))
        self.assertEqual(
            financials["outstanding_customer_balances"], Decimal("60.00")
        )
        self.assertEqual(financials["today_sales_value"], Decimal("100.00"))
        self.assertEqual(response.data["inventory"]["total_stock_quantity"], 3)
        self.assertEqual(response.data["inventory"]["low_stock_products_count"], 1)
        self.assertEqual(
            response.data["inventory"]["inventory_value"], Decimal("60.00")
        )
        self.assertEqual(response.data["sales_by_product"][0]["quantity_sold"], 2)
        self.assertEqual(len(response.data["recent_sales"]), 1)
        self.assertEqual(response.data["sales_trend"][-1]["sales_count"], 1)
        self.assertEqual(
            response.data["expense_trend"][-1]["expenses"], Decimal("20.00")
        )

    def test_dashboard_only_includes_the_authenticated_business(self):
        other_user = User.objects.create_user(
            username="dashboard-outsider", password="safe-password"
        )
        self.client.force_authenticate(other_user)
        business = self.client.post(
            "/api/businesses/", {"name": "Other Shop"}, format="json"
        )
        self.assertEqual(business.status_code, 201)

        response = self.client.get("/api/dashboard/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["financials"]["total_revenue"], Decimal("0.00"))
        self.assertEqual(response.data["financials"]["total_expenses"], Decimal("0.00"))
        self.assertEqual(response.data["inventory"]["total_products"], 0)
        self.assertEqual(response.data["recent_sales"], [])
