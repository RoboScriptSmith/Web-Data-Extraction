"""CSV and JSON persistence helpers for scraped reviews."""

import csv
import json
from pathlib import Path
import re
from typing import Dict, List


FIELDNAMES = ["Product", "Name", "Rating", "CommentHead", "Comment"]


def slugify_product(query: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", (query or "reviews").strip().lower()).strip("_")
    return cleaned or "reviews"


def export_reviews_csv(reviews: List[Dict[str, str]], output_dir: str, query: str) -> Path:
    """Write extracted reviews to a clean UTF-8 CSV file."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{slugify_product(query)}.csv"
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        for row in reviews:
            writer.writerow(row)
    return target


def export_reviews_json(reviews: List[Dict[str, str]], output_dir: str, query: str) -> Path:
    """Write extracted reviews to a formatted JSON file."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{slugify_product(query)}.json"
    target.write_text(json.dumps(reviews, indent=2, ensure_ascii=False), encoding="utf-8")
    return target
