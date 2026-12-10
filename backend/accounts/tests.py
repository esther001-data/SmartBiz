from django.contrib.auth.models import User
from rest_framework.test import APITestCase


class RegistrationTests(APITestCase):
    def test_registration_hashes_password_and_rejects_duplicate_email(self):
        payload = {
            "username": "owner",
            "email": "Owner@example.com",
            "first_name": "Biz",
            "last_name": "Owner",
            "password": "CorrectHorseBattery9!",
        }
        response = self.client.post("/api/auth/register/", payload, format="json")
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="owner")
        self.assertNotEqual(user.password, payload["password"])
        self.assertTrue(user.check_password(payload["password"]))

        payload["username"] = "another"
        response = self.client.post("/api/auth/register/", payload, format="json")
        self.assertEqual(response.status_code, 400)

    def test_login_returns_jwt_and_profile_can_be_updated(self):
        user = User.objects.create_user(
            username="existing",
            email="existing@example.com",
            password="CorrectHorseBattery9!",
        )
        response = self.client.post(
            "/api/auth/login/",
            {"username": "existing", "password": "CorrectHorseBattery9!"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {response.data['access']}"
        )
        response = self.client.patch(
            "/api/auth/me/",
            {"first_name": "Amina", "email": "amina@example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertEqual(user.first_name, "Amina")
        self.assertEqual(user.email, "amina@example.com")
