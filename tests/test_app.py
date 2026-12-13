import unittest

from roadguard import create_app


class ApplicationFactoryTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE_PATH": ":memory:",
                "SECRET_KEY": "test-key",
            }
        )
        self.client = self.app.test_client()

    def test_dashboard_renders_foundation_status(self):
        response = self.client.get("/dashboard")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"NOT CONNECTED", response.data)
        self.assertIn(b"NOT TRAINED", response.data)

    def test_health_checks_database_connection(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {"status": "ok", "database": "connected"},
        )

    def test_all_frontend_pages_render_with_shared_navigation(self):
        paths = [
            "/",
            "/dashboard",
            "/live-monitoring",
            "/ai-modules",
            "/sensors",
            "/risk",
            "/driver-monitoring",
            "/people-animals",
            "/alerts",
            "/analytics",
            "/logs",
            "/login",
        ]

        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn(b"Main navigation", response.data)
                self.assertIn(b"NOT CONNECTED", response.data)

    def test_navigation_marks_current_page(self):
        response = self.client.get("/sensors")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'href="/sensors" aria-current="page"', response.data)

    def test_unknown_page_returns_404(self):
        response = self.client.get("/not-a-roadguard-page")

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
