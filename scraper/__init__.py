"""Modular HTML fetching, review parsing, and export utilities."""

from scraper.client import ScraperClient
from scraper.exporter import export_reviews_csv, export_reviews_json, save_reviews_to_mongo
from scraper.parser import ProductReview, build_search_url, extract_first_product_url, parse_reviews

__all__ = [
    "ProductReview",
    "ScraperClient",
    "build_search_url",
    "export_reviews_csv",
    "export_reviews_json",
    "extract_first_product_url",
    "parse_reviews",
    "save_reviews_to_mongo",
]
