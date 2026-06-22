# URL Shortener

A simple URL shortener built with Flask and SQLite.

## Features

- **POST `/api/shorten`** — Accept a long URL and return a unique short code
- **GET `/<short_code>`** — Redirect to the original URL
- **Web UI** — Paste a URL at `/` and copy the shortened link

## Setup

```bash
cd url-shortener
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

## API Usage

```bash
curl -X POST http://localhost:5000/api/shorten \
  -H "Content-Type: application/json" \
  -d "{\"url\": \"https://example.com/very/long/path\"}"
```

Response:

```json
{
  "short_code": "aB3xYz",
  "short_url": "http://localhost:5000/aB3xYz",
  "original_url": "https://example.com/very/long/path"
}
```

Visit the `short_url` to be redirected to the original.
