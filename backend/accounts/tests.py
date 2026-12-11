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
        self.assertFalse(response.data["is_staff"])
        self.assertFalse(response.data["is_superuser"])

    def test_current_profile_exposes_staff_and_superuser_flags(self):
        accounts = (
            (
                User.objects.create_user(
                    username="staff-profile",
                    password="safe-password",
                    is_staff=True,
                ),
                True,
                False,
            ),
            (
                User.objects.create_superuser(
                    username="superuser-profile",
                    email="superuser-profile@example.com",
                    password="safe-password",
                ),
                True,
                True,
            ),
        )

        for account, expected_staff, expected_superuser in accounts:
            with self.subTest(username=account.username):
                self.client.force_authenticate(account)
                response = self.client.get("/api/auth/me/")

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data["is_staff"], expected_staff)
                self.assertEqual(response.data["is_superuser"], expected_superuser)
