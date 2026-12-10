from decimal import Decimal
from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from customers.models import Customer
from expenses.models import Expense
from inventory.models import Product
from sales.models import Sale, SaleItem


class ReportsTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="reports-owner", password="safe-password"
        )
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/businesses/", {"name": "Reports Shop"}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.business_id = response.data["id"]

    def create_current_transactions(self):
        customer = Customer.objects.create(
            business_id=self.business_id,
            full_name="Report Customer",
            outstanding_balance=Decimal("75.00"),
        )
        product = Product.objects.create(
            business_id=self.business_id,
            name="Rice",
            sku="RICE-01",
            buying_price=Decimal("30.00"),
            selling_price=Decimal("50.00"),
            quantity=5,
        )
        sale = Sale.objects.create(
            business_id=self.business_id,
            customer=customer,
            customer_name=customer.full_name,
            recorded_by=self.user,
            total_amount=Decimal("100.00"),
            amount_paid=Decimal("25.00"),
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
            title="Transport",
            category="transport",
            amount=Decimal("15.00"),
            date=timezone.localdate(),
        )

    def test_date_filtered_report_keeps_revenue_separate_from_collected_payments(self):
        self.create_current_transactions()
        today = timezone.localdate().isoformat()

        response = self.client.get(
            f"/api/reports/?start_date={today}&end_date={today}"
        )

        self.assertEqual(response.status_code, 200)
        summary = response.data["summary"]
        self.assertEqual(summary["sales_count"], 1)
        self.assertEqual(summary["revenue"], Decimal("100.00"))
        self.assertEqual(summary["payments_received"], Decimal("25.00"))
        self.assertEqual(summary["expenses"], Decimal("15.00"))
        self.assertEqual(summary["basic_net_profit"], Decimal("85.00"))
        self.assertEqual(
            summary["outstanding_customer_balances"], Decimal("75.00")
        )
        self.assertEqual(response.data["daily_sales"][0]["sales_count"], 1)
        self.assertEqual(response.data["payment_summary"][0]["payments_received"], Decimal("25.00"))
        self.assertEqual(response.data["expense_by_category"][0]["total"], Decimal("15.00"))
        self.assertEqual(response.data["product_sales"][0]["quantity_sold"], 2)

    def test_date_filters_validate_and_exclude_out_of_range_transactions(self):
        self.create_current_transactions()
        yesterday = (timezone.localdate() - timedelta(days=1)).isoformat()

        response = self.client.get(
            f"/api/reports/?start_date={yesterday}&end_date={yesterday}"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["summary"]["revenue"], Decimal("0.00"))
        self.assertEqual(response.data["summary"]["expenses"], Decimal("0.00"))
        self.assertEqual(
            response.data["summary"]["outstanding_customer_balances"],
            Decimal("75.00"),
        )
        self.assertEqual(
            self.client.get("/api/reports/?start_date=invalid").status_code, 400
        )
