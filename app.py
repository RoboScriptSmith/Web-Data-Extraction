"""Flask web application for extracting product reviews cleanly."""

import logging
from flask import Flask, jsonify, render_template, request

from config import load_config
from scraper import (
    ScraperClient,
    build_search_url,
    export_reviews_csv,
    extract_first_product_url,
    parse_reviews,
    save_reviews_to_mongo,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)


def run_extraction_pipeline(query: str, client: ScraperClient = None):
    cfg = load_config()
    owned_client = client is None
    active_client = client or ScraperClient(timeout=cfg.request_timeout)
    try:
        search_url = build_search_url(query, base_url=cfg.base_url)
        search_html = active_client.fetch_html(search_url)
        product_url = extract_first_product_url(search_html, base_url=cfg.base_url)
        if not product_url:
            return [], None

        product_html = active_client.fetch_html(product_url)
        reviews = parse_reviews(product_html, product_name=query.strip())
        csv_path = export_reviews_csv(reviews, cfg.export_dir, query) if reviews else None
        if reviews and cfg.mongo_enabled:
            try:
                save_reviews_to_mongo(
                    reviews,
                    mongo_uri=cfg.mongo_uri,
                    db_name=cfg.mongo_db,
                    collection_name=cfg.mongo_collection,
                )
            except Exception as exc:
                logger.warning("Skipping optional MongoDB persistence: %s", exc)
        return reviews, str(csv_path) if csv_path else None
    finally:
        if owned_client:
            active_client.close()


@app.route("/", methods=["GET"])
def homepage():
    return render_template("index.html")


@app.route("/review", methods=["GET", "POST"])
def review_search():
    if request.method != "POST":
        return render_template("index.html")
    query = (request.form.get("content") or "").strip()
    if not query:
        return render_template("index.html"), 400
    try:
        reviews, _ = run_extraction_pipeline(query)
    except Exception as exc:
        logger.error("Extraction failed: %s", exc)
        return render_template("result.html", reviews=[]), 502
    return render_template("result.html", reviews=reviews)


@app.route("/api/v1/health", methods=["GET"])
def health_check():
    cfg = load_config()
    return jsonify({"status": "ok", "mongo_configured": cfg.mongo_enabled})


@app.route("/api/v1/scrape", methods=["POST"])
def api_scrape():
    payload = request.get_json(silent=True) or {}
    query = (payload.get("query") or "").strip()
    if not query:
        return jsonify({"error": "Field 'query' is required."}), 400
    try:
        reviews, csv_path = run_extraction_pipeline(query)
    except Exception as exc:
        logger.error("API extraction failed: %s", exc)
        return jsonify({"error": str(exc)}), 502
    return jsonify({"query": query, "count": len(reviews), "csv_path": csv_path, "reviews": reviews})


if __name__ == "__main__":
    app.run(host="0.0.0.0")
