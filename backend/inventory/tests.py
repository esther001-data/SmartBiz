from django.contrib.auth.models import User
from rest_framework.test import APITestCase


class InventoryTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="owner", password="safe-password")
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/businesses/", {"name": "Test Shop"}, format="json"
        )
        self.assertEqual(response.status_code, 201)

    def test_product_stock_adjustments_are_audited(self):
        response = self.client.post(
            "/api/products/",
            {
                "name": "Tea",
                "sku": "TEA-01",
                "buying_price": "100.00",
                "selling_price": "150.00",
                "quantity": 5,
                "minimum_stock": 2,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        product_id = response.data["id"]
        self.assertEqual(response.data["stock_status"], "in_stock")
        self.assertEqual(response.data["inventory_value"], "500.00")
        movements = self.client.get("/api/stock-movements/").data
        self.assertEqual(len(movements), 1)

        response = self.client.patch(
            f"/api/products/{product_id}/", {"quantity": 2}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["stock_status"], "low_stock")
        movements = self.client.get("/api/stock-movements/").data
        self.assertEqual(len(movements), 2)
        self.assertEqual(movements[0]["quantity_change"], -3)

    def test_duplicate_sku_is_rejected_within_business(self):
        product = {
            "name": "Tea",
            "sku": "TEA-01",
            "buying_price": "100.00",
            "selling_price": "150.00",
        }
        self.assertEqual(
            self.client.post("/api/products/", product, format="json").status_code,
            201,
        )
        duplicate = dict(product, name="Different Tea")
        self.assertEqual(
            self.client.post("/api/products/", duplicate, format="json").status_code,
            400,
        )
