from django.conf import settings
from django.test import SimpleTestCase
from django.urls import resolve


class ConfigurableAdminUrlTests(SimpleTestCase):
    def test_old_admin_url_is_not_mounted_when_a_custom_path_is_configured(self):
        if settings.ADMIN_URL == "admin/":
            self.skipTest("Set ADMIN_URL to a custom path to check the legacy URL.")

        self.assertEqual(self.client.get("/admin/").status_code, 404)
        self.assertEqual(
            resolve(f"/{settings.ADMIN_URL}").url_name,
            "index",
        )
