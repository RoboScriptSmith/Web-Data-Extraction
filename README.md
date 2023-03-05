# Web-Data-Extraction

A Flask and Python web data extraction tool for searching product pages, parsing customer reviews cleanly with `lxml`, exporting UTF-8 CSV/JSON reports, and optionally persisting records to MongoDB.

## Features

- **Modular Scraper Package (`scraper/`)**: Separates HTTP retries (`client.py`), DOM extraction (`parser.py`), and CSV/JSON/MongoDB export (`exporter.py`).
- **Environment-Safe Config (`config.py`)**: Reads optional MongoDB credentials and timeout settings from environment variables instead of hardcoded strings.
- **Web UI & JSON API (`app.py`)**: Provides both Jinja HTML search/result pages and `/api/v1/scrape` + `/api/v1/health` JSON endpoints.
- **Verified Offline Test Suite (`tests/`)**: `unittest` tests cover URL building, HTML fixture review parsing, UTF-8 CSV/JSON export, and Flask routes.

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Open `http://localhost:5000` in your browser or run the test suite:

```bash
python -m unittest discover -s tests -v
```

---
Release Version: `1.0.0`
