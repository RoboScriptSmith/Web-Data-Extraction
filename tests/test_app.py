import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import app as web_app


FIXTURE_HTML = (Path(__file__).resolve().parent / "fixtures" / "sample_reviews.html").read_text(
    encoding="utf-8"
)


class _StubClient:
    def fetch_html(self, _url: str) -> str:
        return FIXTURE_HTML

    def close(self) -> None:
        pass


class TestWebDataExtractionApp(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.client = web_app.app.test_client()

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_homepage_and_health_endpoints(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        health = self.client.get("/api/v1/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json()["status"], "ok")

    def test_validation_and_mocked_scrape_routes(self):
        bad_api = self.client.post("/api/v1/scrape", json={"query": "  "})
        self.assertEqual(bad_api.status_code, 400)

        with patch.dict(os.environ, {"EXPORT_DIR": self.tmp_dir.name}, clear=False):
            with patch("app.ScraperClient", return_value=_StubClient()):
                resp = self.client.post("/api/v1/scrape", json={"query": "iphone 11"})
                self.assertEqual(resp.status_code, 200)
                data = resp.get_json()
                self.assertEqual(data["count"], 2)
                self.assertTrue(Path(data["csv_path"]).exists())

                html_resp = self.client.post("/review", data={"content": "iphone 11"})
                self.assertEqual(html_resp.status_code, 200)
                self.assertIn(b"Rohan Sharma", html_resp.data)


if __name__ == "__main__":
    unittest.main()
