from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from rest_framework.test import APITestCase

from businesses.models import Business, BusinessMembership
from customers.models import Customer
from expenses.models import Expense
from inventory.models import Product, StockMovement
from sales.models import Sale
from suppliers.models import Purchase, Supplier


class BusinessIsolationTests(APITestCase):
    def test_staff_and_superusers_cannot_create_businesses(self):
        accounts = (
            User.objects.create_user(
                username="staff-account",
                password="safe-password",
                is_staff=True,
            ),
            User.objects.create_superuser(
                username="superuser-account",
                email="superuser@example.com",
                password="safe-password",
            ),
        )

        for account in accounts:
            with self.subTest(username=account.username):
                self.client.force_authenticate(account)
                response = self.client.post(
                    "/api/businesses/",
                    {"name": "Should Not Be Created"},
                    format="json",
                )

                self.assertEqual(response.status_code, 403)
                self.assertIn("administrator panel", str(response.data["detail"]))
                self.assertFalse(
                    BusinessMembership.objects.filter(user=account).exists()
                )

    def test_business_and_business_data_are_scoped_to_members(self):
        owner = User.objects.create_user(username="owner", password="safe-password")
        outsider = User.objects.create_user(username="outsider", password="safe-password")
        self.client.force_authenticate(owner)
        created = self.client.post(
            "/api/businesses/",
            {"name": "Owner Shop", "industry": "Retail"},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        business_id = created.data["id"]
        product = self.client.post(
            "/api/products/",
            {
                "name": "Owner Product",
                "sku": "OWN-01",
                "buying_price": "10.00",
                "selling_price": "15.00",
            },
            format="json",
        )
        self.assertEqual(product.status_code, 201)

        self.client.force_authenticate(outsider)
        self.assertEqual(self.client.get("/api/businesses/").data, [])
        self.assertEqual(self.client.get(f"/api/businesses/{business_id}/").status_code, 404)
        self.assertEqual(
            self.client.get(f"/api/products/{product.data['id']}/").status_code, 404
        )
        self.assertEqual(
            self.client.post(
                "/api/products/",
                {
                    "name": "Hidden",
                    "sku": "HIDDEN-01",
                    "buying_price": "1.00",
                    "selling_price": "2.00",
                },
                format="json",
            ).status_code,
            403,
        )


class DemoDataCommandTests(TestCase):
    def test_seed_command_creates_realistic_demo_records_and_refuses_to_repeat(self):
        user = User.objects.create_user(username="demo-seed-owner")
        call_command(
            "seed_demo_data",
            username=user.username,
            stdout=StringIO(),
        )
        business = Business.objects.get(memberships__user=user)

        self.assertEqual(BusinessMembership.objects.filter(user=user).count(), 1)
        self.assertEqual(Product.objects.filter(business=business).count(), 20)
        self.assertEqual(Customer.objects.filter(business=business).count(), 12)
        self.assertEqual(Supplier.objects.filter(business=business).count(), 4)
        self.assertEqual(Sale.objects.filter(business=business).count(), 21)
        self.assertEqual(Expense.objects.filter(business=business).count(), 14)
        self.assertEqual(Purchase.objects.filter(business=business).count(), 4)
        self.assertTrue(
            Customer.objects.filter(
                business=business, outstanding_balance__gt=0
            ).exists()
        )
        self.assertTrue(
            StockMovement.objects.filter(
                business=business, movement_type=StockMovement.PURCHASE
            ).exists()
        )
        self.assertTrue(
            Product.objects.filter(business=business, quantity=0).exists()
        )

        with self.assertRaises(CommandError):
            call_command(
                "seed_demo_data",
                username=user.username,
                stdout=StringIO(),
            )
        self.assertEqual(Product.objects.filter(business=business).count(), 20)
