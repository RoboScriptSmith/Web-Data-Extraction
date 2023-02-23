import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock

from scraper.exporter import export_reviews_csv, export_reviews_json, save_reviews_to_mongo


class TestExporter(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.reviews = [
            {
                "Product": "iphone 11",
                "Name": "Asha",
                "Rating": "5",
                "CommentHead": "Great phone",
                "Comment": "Smooth performance, crisp screen.",
            }
        ]

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_csv_and_json_export_preserve_utf8_fields(self):
        csv_path = export_reviews_csv(self.reviews, self.tmp_dir.name, "iPhone 11 Pro")
        json_path = export_reviews_json(self.reviews, self.tmp_dir.name, "iPhone 11 Pro")

        with csv_path.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Name"], "Asha")

        loaded = json.loads(json_path.read_text(encoding="utf-8"))
        self.assertEqual(loaded[0]["Rating"], "5")

    def test_mongo_save_skips_when_uri_empty_and_uses_injected_client(self):
        self.assertEqual(save_reviews_to_mongo(self.reviews, ""), 0)
        mock_col = MagicMock()
        mock_col.insert_many.return_value = MagicMock(inserted_ids=["1"])
        mock_client = MagicMock()
        mock_client.__getitem__.return_value.__getitem__.return_value = mock_col

        inserted = save_reviews_to_mongo(
            self.reviews,
            "mongodb://localhost:27017",
            client_factory=lambda _uri: mock_client,
        )
        self.assertEqual(inserted, 1)
        mock_col.insert_many.assert_called_once()


if __name__ == "__main__":
    unittest.main()
