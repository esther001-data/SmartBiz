from decimal import Decimal
import threading
from concurrent.futures import ThreadPoolExecutor

from django.contrib.auth.models import User
from django.db import close_old_connections
from django.test import TransactionTestCase, skipUnlessDBFeature
from rest_framework import serializers
from rest_framework.test import APIClient, APIRequestFactory, APITestCase

from businesses.models import Business, BusinessMembership
from customers.models import Customer
from inventory.models import Product, StockMovement
from .models import Sale
from .serializers import SaleCreateSerializer


class SaleWorkflowTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="owner", password="safe-password")
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/businesses/", {"name": "Sales Test Shop"}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.business_id = response.data["id"]

    def create_product(self, sku, quantity, price="100.00"):
        response = self.client.post(
            "/api/products/",
            {
                "name": f"Product {sku}",
                "sku": sku,
                "buying_price": "60.00",
                "selling_price": price,
                "quantity": quantity,
                "minimum_stock": 1,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        return response.data

    def test_overselling_rejected_without_changing_stock_or_ledger(self):
        product = self.create_product("ONLY-2", 2)

        response = self.client.post(
            "/api/sales/",
            {
                "items": [{"product_id": product["id"], "quantity": 3}],
                "payment_method": "cash",
                "amount_paid": "300.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            Product.objects.get(pk=product["id"]).quantity,
            2,
        )
        self.assertEqual(Sale.objects.count(), 0)
        self.assertEqual(StockMovement.objects.filter(movement_type=StockMovement.SALE).count(), 0)

    def test_credit_sale_reduces_stock_and_updates_customer_balance(self):
        product = self.create_product("CREDIT-5", 5)
        customer = self.client.post(
            "/api/customers/",
            {"full_name": "Credit Customer"},
            format="json",
        )
        self.assertEqual(customer.status_code, 201)

        response = self.client.post(
            "/api/sales/",
            {
                "customer_id": customer.data["id"],
                "items": [{"product_id": product["id"], "quantity": 2}],
                "payment_method": "credit",
                "amount_paid": "25.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["total_amount"], "200.00")
        self.assertEqual(response.data["amount_paid"], "25.00")
        self.assertEqual(response.data["balance_due"], "175.00")
        self.assertEqual(response.data["payment_status"], Sale.PARTIALLY_PAID)
        self.assertEqual(
            Customer.objects.get(pk=customer.data["id"]).outstanding_balance,
            Decimal("175.00"),
        )
        product_record = Product.objects.get(pk=product["id"])
        self.assertEqual(product_record.quantity, 3)
        sale_movement = StockMovement.objects.get(
            movement_type=StockMovement.SALE, product_id=product["id"]
        )
        self.assertEqual(sale_movement.quantity_change, -2)
        self.assertEqual(sale_movement.quantity_after, 3)

    def test_credit_sale_requires_a_customer(self):
        product = self.create_product("WALKIN-CREDIT", 2)
        response = self.client.post(
            "/api/sales/",
            {
                "items": [{"product_id": product["id"], "quantity": 1}],
                "payment_method": "credit",
                "amount_paid": "0.00",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Sale.objects.count(), 0)
        product_record = Product.objects.get(pk=product["id"])
        self.assertEqual(product_record.quantity, 2)

    def test_mpesa_is_recorded_as_manual_payment(self):
        product = self.create_product("MPESA-MANUAL", 1)
        response = self.client.post(
            "/api/sales/",
            {
                "items": [{"product_id": product["id"], "quantity": 1}],
                "payment_method": "mpesa_manual",
                "amount_paid": "100.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["payment_method"], Sale.MPESA_MANUAL)
        self.assertEqual(response.data["payment_status"], Sale.PAID)

    def test_locked_price_is_revalidated_before_sale_is_committed(self):
        product = self.create_product("PRICE-RACE", 2)
        request = APIRequestFactory().post("/api/sales/")
        request.user = self.user
        serializer = SaleCreateSerializer(
            data={
                "items": [{"product_id": product["id"], "quantity": 1}],
                "payment_method": "cash",
                "amount_paid": "100.00",
            },
            context={
                "request": request,
                "business": Business.objects.get(pk=self.business_id),
            },
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        Product.objects.filter(pk=product["id"]).update(
            selling_price=Decimal("125.00")
        )

        with self.assertRaises(serializers.ValidationError):
            serializer.save()

        product_record = Product.objects.get(pk=product["id"])
        self.assertEqual(product_record.quantity, 2)
        self.assertEqual(Sale.objects.count(), 0)
        self.assertEqual(
            StockMovement.objects.filter(movement_type=StockMovement.SALE).count(),
            0,
        )


class ConcurrentSaleTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        self.user = User.objects.create_user(
            username="concurrent-owner", password="safe-password"
        )
        self.business = Business.objects.create(name="Concurrent Sales Shop")
        BusinessMembership.objects.create(
            business=self.business, user=self.user, role=BusinessMembership.OWNER
        )
        self.product = Product.objects.create(
            business=self.business,
            name="Limited Stock",
            sku="LIMITED-03",
            buying_price=Decimal("60.00"),
            selling_price=Decimal("100.00"),
            quantity=3,
        )

    @skipUnlessDBFeature("has_select_for_update")
    def test_simultaneous_sales_cannot_oversell_locked_product(self):
        barrier = threading.Barrier(2)

        def place_sale():
            close_old_connections()
            try:
                user = User.objects.get(pk=self.user.pk)
                client = APIClient()
                client.force_authenticate(user=user)
                barrier.wait(timeout=15)
                response = client.post(
                    "/api/sales/",
                    {
                        "items": [
                            {"product_id": self.product.pk, "quantity": 2}
                        ],
                        "payment_method": "cash",
                        "amount_paid": "200.00",
                    },
                    format="json",
                )
                return response.status_code
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as executor:
            statuses = list(executor.map(lambda _: place_sale(), range(2)))

        self.assertCountEqual(statuses, [201, 400])
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 1)
        self.assertEqual(Sale.objects.filter(business=self.business).count(), 1)
        self.assertEqual(
            StockMovement.objects.filter(
                business=self.business, movement_type=StockMovement.SALE
            ).count(),
            1,
        )
