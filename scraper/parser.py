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
