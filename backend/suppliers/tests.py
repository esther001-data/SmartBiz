from decimal import Decimal

from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from inventory.models import Product, StockMovement
from .models import Purchase, Supplier


class SupplierPurchaseTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="supplier-owner", password="safe-password"
        )
        self.client.force_authenticate(self.user)
        business = self.client.post(
            "/api/businesses/", {"name": "Supplier Test Shop"}, format="json"
        )
        self.assertEqual(business.status_code, 201)
        supplier = self.client.post(
            "/api/suppliers/",
            {
                "name": "Wholesale Co",
                "contact_person": "Sam Supplier",
                "phone": "+254700000000",
                "outstanding_balance": "999.00",
            },
            format="json",
        )
        self.assertEqual(supplier.status_code, 201)
        self.supplier = supplier.data
        product = self.client.post(
            "/api/products/",
            {
                "name": "Tea",
                "sku": "TEA-001",
                "buying_price": "55.00",
                "selling_price": "100.00",
                "quantity": 2,
                "minimum_stock": 1,
            },
            format="json",
        )
        self.assertEqual(product.status_code, 201)
        self.product = product.data

    def test_purchase_updates_stock_ledger_and_supplier_balance(self):
        response = self.client.post(
            "/api/purchases/",
            {
                "supplier_id": self.supplier["id"],
                "items": [
                    {
                        "product_id": self.product["id"],
                        "quantity": 3,
                        "unit_cost": "60.00",
                    }
                ],
                "amount_paid": "40.00",
                "payment_method": "credit",
                "date": "2026-02-12",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["total_amount"], "180.00")
        self.assertEqual(response.data["balance_due"], "140.00")
        self.assertEqual(response.data["payment_status"], Purchase.PARTIALLY_PAID)
        supplier = Supplier.objects.get(pk=self.supplier["id"])
        self.assertEqual(supplier.outstanding_balance, Decimal("140.00"))
        product = Product.objects.get(pk=self.product["id"])
        self.assertEqual(product.quantity, 5)
        self.assertEqual(product.buying_price, Decimal("60.00"))
        movement = StockMovement.objects.get(
            product=product, movement_type=StockMovement.PURCHASE
        )
        self.assertEqual(movement.quantity_change, 3)
        self.assertEqual(movement.quantity_after, 5)
        self.assertEqual(
            self.client.get(
                f"/api/purchases/?supplier={self.supplier['id']}"
            ).data[0]["purchase_number"],
            response.data["purchase_number"],
        )

    def test_supplier_balance_is_read_only_and_foreign_suppliers_are_hidden(self):
        self.assertEqual(self.supplier["outstanding_balance"], "0.00")
        outsider = User.objects.create_user(
            username="supplier-outsider", password="safe-password"
        )
        self.client.force_authenticate(outsider)
        self.assertEqual(self.client.get("/api/suppliers/").data, [])
        self.assertEqual(self.client.get("/api/purchases/").data, [])
