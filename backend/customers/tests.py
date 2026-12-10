from django.contrib.auth.models import User
from rest_framework.test import APITestCase


class CustomerTests(APITestCase):
    def test_customer_creation_and_balance_are_scoped_and_read_only(self):
        owner = User.objects.create_user(username="owner", password="safe-password")
        outsider = User.objects.create_user(username="outsider", password="safe-password")
        self.client.force_authenticate(owner)
        self.client.post("/api/businesses/", {"name": "Owner Shop"}, format="json")
        response = self.client.post(
            "/api/customers/",
            {
                "full_name": "Amina Customer",
                "phone": "+254700000000",
                "outstanding_balance": "100.00",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["outstanding_balance"], "0.00")

        self.client.force_authenticate(outsider)
        self.assertEqual(self.client.get("/api/customers/").data, [])
