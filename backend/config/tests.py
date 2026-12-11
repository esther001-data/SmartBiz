from pathlib import Path
from tempfile import TemporaryDirectory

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


class FrontendRouteTests(SimpleTestCase):
    def test_root_and_client_routes_serve_the_react_entry_point(self):
        with TemporaryDirectory() as frontend_dir:
            Path(frontend_dir, "index.html").write_text(
                '<html><div id="root"></div></html>',
                encoding="utf-8",
            )
            with self.settings(FRONTEND_DIST_DIR=Path(frontend_dir)):
                for route in ("/", "/sales/history"):
                    with self.subTest(route=route):
                        response = self.client.get(route)

                        self.assertEqual(response.status_code, 200)
                        self.assertEqual(response["Content-Type"], "text/html")
                        self.assertIn(
                            b'<div id="root"></div>',
                            b"".join(response.streaming_content),
                        )

    def test_unknown_api_route_does_not_fall_through_to_react(self):
        response = self.client.get("/api/not-a-real-endpoint/")

        self.assertEqual(response.status_code, 404)
