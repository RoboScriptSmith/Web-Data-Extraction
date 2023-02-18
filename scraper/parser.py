"""HTML parser extracting product search links and customer reviews."""

from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from typing import Dict, List, Optional
from urllib.parse import quote_plus, urljoin

try:
    from bs4 import BeautifulSoup  # type: ignore
except ImportError:  # pragma: no cover - fallback uses lxml/stdlib
    BeautifulSoup = None

from lxml import html as lxml_html


@dataclass(frozen=True)
class ProductReview:
    """Structured representation of a single scraped customer review."""

    Product: str
    Name: str
    Rating: str
    CommentHead: str
    Comment: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


def build_search_url(query: str, base_url: str = "https://www.flipkart.com") -> str:
    cleaned = " ".join((query or "").split())
    if not cleaned:
        raise ValueError("Search query cannot be empty.")
    return f"{base_url.rstrip('/')}/search?q={quote_plus(cleaned)}"


def extract_first_product_url(search_html: str, base_url: str = "https://www.flipkart.com") -> Optional[str]:
    """Locate the first non-sponsored product link on a search results page."""
    if not search_html:
        return None
    tree = lxml_html.fromstring(search_html)
    # Try known product card containers first, then fallback to generic product anchor
    links = tree.xpath(
        "//div[contains(@class, '_1AtVbE')]//a[@href]/@href | //a[contains(@href, '/p/')]/@href"
    )
    for href in links:
        if href and "/p/" in href:
            return urljoin(base_url.rstrip("/") + "/", href)
    return None



def _first_text(node, xpaths: List[str], default: str) -> str:
    for xp in xpaths:
        matches = node.xpath(xp)
        for item in matches:
            text = " ".join(item.itertext()).strip() if hasattr(item, "itertext") else str(item).strip()
            if text:
                return text
    return default


def parse_reviews(product_html: str, product_name: str, limit: int = 50) -> List[Dict[str, str]]:
    """Parse customer reviews from product page HTML safely."""
    if not product_html or not product_html.strip():
        return []

    tree = lxml_html.fromstring(product_html)
    boxes = tree.xpath("//div[contains(@class, '_16PBlm') or contains(@class, 'review-card')]")

    results: List[Dict[str, str]] = []
    for box in boxes[:limit]:
        name = _first_text(
            box,
            [".//p[contains(@class, '_2sc7ZR')]", ".//span[contains(@class, 'reviewer-name')]"],
            "Anonymous",
        )
        rating = _first_text(
            box,
            [".//div[contains(@class, '_3LWZlK')]", ".//span[contains(@class, 'rating')]"],
            "No Rating",
        )
        heading = _first_text(
            box,
            [".//p[contains(@class, '_2-N8zT')]", ".//h3[contains(@class, 'review-heading')]"],
            "No Comment Heading",
        )
        comment = _first_text(
            box,
            [".//div[contains(@class, 't-ZTKy')]//div", ".//p[contains(@class, 'review-body')]"],
            "No Comment Text",
        )
        review = ProductReview(
            Product=product_name,
            Name=name,
            Rating=rating,
            CommentHead=heading,
            Comment=comment,
        )
        results.append(review.to_dict())

    return results
