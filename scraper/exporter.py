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



def save_reviews_to_mongo(
    reviews: List[Dict[str, str]],
    mongo_uri: str,
    db_name: str = "review_scrap",
    collection_name: str = "review_scrap_data",
    client_factory=None,
) -> int:
    """Insert reviews into MongoDB when MONGO_URI is configured; returns inserted count."""
    if not reviews or not (mongo_uri or "").strip():
        return 0
    if client_factory is None:
        import pymongo  # type: ignore

        client_factory = pymongo.MongoClient
    client = client_factory(mongo_uri)
    try:
        collection = client[db_name][collection_name]
        result = collection.insert_many(list(reviews))
        return len(getattr(result, "inserted_ids", reviews))
    finally:
        if hasattr(client, "close"):
            client.close()
