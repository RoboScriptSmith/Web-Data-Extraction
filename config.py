"""Environment-based configuration for Web-Data-Extraction."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class ExtractorConfig:
    """Runtime configuration loaded safely from environment variables."""

    mongo_uri: str = ""
    mongo_db: str = "review_scrap"
    mongo_collection: str = "review_scrap_data"
    request_timeout: float = 15.0
    export_dir: str = "./exports"
    base_url: str = "https://www.flipkart.com"

    @property
    def mongo_enabled(self) -> bool:
        return bool(self.mongo_uri.strip())


def load_config() -> ExtractorConfig:
    raw_timeout = os.getenv("REQUEST_TIMEOUT", "15")
    try:
        timeout = max(2.0, min(60.0, float(raw_timeout)))
    except ValueError:
        timeout = 15.0

    return ExtractorConfig(
        mongo_uri=os.getenv("MONGO_URI", "").strip(),
        mongo_db=os.getenv("MONGO_DB", "review_scrap").strip() or "review_scrap",
        mongo_collection=os.getenv("MONGO_COLLECTION", "review_scrap_data").strip()
        or "review_scrap_data",
        request_timeout=timeout,
        export_dir=os.getenv("EXPORT_DIR", "./exports").strip() or "./exports",
        base_url=os.getenv("TARGET_BASE_URL", "https://www.flipkart.com").rstrip("/"),
    )
