from django.contrib.auth.models import User
from rest_framework.test import APITestCase


class BusinessIsolationTests(APITestCase):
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
