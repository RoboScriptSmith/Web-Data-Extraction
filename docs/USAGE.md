# Usage Guide

## Configuration

Copy `.env.example` to `.env` if you want to enable optional MongoDB persistence:

```env
MONGO_URI=mongodb+srv://<user>:<password>@<cluster>/<db>
MONGO_DB=review_scrap
MONGO_COLLECTION=review_scrap_data
EXPORT_DIR=./exports
```

Leave `MONGO_URI` blank to export reviews strictly to UTF-8 CSV/JSON inside `EXPORT_DIR`.

## Endpoints

- `GET /`: Search form page
- `POST /review`: Scrapes reviews for the submitted `content` query and renders `templates/result.html`
- `GET /api/v1/health`: Health and MongoDB configuration status
- `POST /api/v1/scrape`: JSON body `{"query": "iphone 11"}` returning extracted reviews and CSV path
