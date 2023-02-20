from pathlib import Path
import unittest

from scraper.parser import build_search_url, extract_first_product_url, parse_reviews


FIXTURE_PATH = Path(__file__).resolve().parent / "fixtures" / "sample_reviews.html"


class TestScraperParser(unittest.TestCase):
    def setUp(self):
        self.sample_html = FIXTURE_PATH.read_text(encoding="utf-8")

    def test_search_url_and_product_link_extraction(self):
        url = build_search_url("iphone 11")
        self.assertEqual(url, "https://www.flipkart.com/search?q=iphone+11")
        with self.assertRaises(ValueError):
            build_search_url("   ")
        prod = extract_first_product_url(self.sample_html)
        self.assertTrue(prod.startswith("https://www.flipkart.com/apple-iphone-11"))

    def test_parse_reviews_handles_complete_and_partial_cards(self):
        reviews = parse_reviews(self.sample_html, product_name="iphone 11")
        self.assertEqual(len(reviews), 2)
        self.assertEqual(reviews[0]["Name"], "Rohan Sharma")
        self.assertEqual(reviews[0]["Rating"], "5")
        self.assertEqual(reviews[0]["CommentHead"], "Awesome camera & battery")
        # Partial second card falls back cleanly instead of reusing previous name/heading
        self.assertEqual(reviews[1]["Name"], "Anonymous")
        self.assertEqual(reviews[1]["CommentHead"], "No Comment Heading")


if __name__ == "__main__":
    unittest.main()
