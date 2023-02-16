"""Polite HTTP session wrapper for fetching product search and review pages."""

from typing import Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


class ScraperClient:
    """HTTP client with timeout enforcement and transient error retries."""

    def __init__(self, timeout: float = 15.0, max_retries: int = 2):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)
        retry = Retry(
            total=max_retries,
            backoff_factor=0.4,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset(["GET"]),
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def fetch_html(self, url: str) -> str:
        """Fetch decoded HTML text for a URL, raising on HTTP failure."""
        response = self.session.get(url, timeout=self.timeout)
        response.encoding = response.encoding or "utf-8"
        response.raise_for_status()
        return response.text

    def close(self) -> None:
        self.session.close()
