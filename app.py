import os
import sqlite3
import string
import random
from datetime import datetime, timezone
from urllib.parse import urlparse

from flask import Flask, g, jsonify, redirect, render_template, request

app = Flask(__name__)
DATABASE = os.path.join(os.path.dirname(__file__), "urls.db")
SHORT_CODE_LENGTH = 6
BASE62 = string.ascii_letters + string.digits


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DATABASE) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_code TEXT UNIQUE NOT NULL,
                original_url TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        db.commit()


def is_valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except ValueError:
        return False


def generate_short_code() -> str:
    db = get_db()
    while True:
        code = "".join(random.choices(BASE62, k=SHORT_CODE_LENGTH))
        existing = db.execute(
            "SELECT 1 FROM urls WHERE short_code = ?", (code,)
        ).fetchone()
        if not existing:
            return code


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/shorten", methods=["POST"])
def shorten():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()

    if not url:
        return jsonify({"error": "URL is required"}), 400

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    if not is_valid_url(url):
        return jsonify({"error": "Invalid URL format"}), 400

    short_code = generate_short_code()
    created_at = datetime.now(timezone.utc).isoformat()

    db = get_db()
    db.execute(
        "INSERT INTO urls (short_code, original_url, created_at) VALUES (?, ?, ?)",
        (short_code, url, created_at),
    )
    db.commit()

    short_url = request.host_url.rstrip("/") + "/" + short_code
    return jsonify({"short_code": short_code, "short_url": short_url, "original_url": url}), 201


@app.route("/<short_code>")
def redirect_to_url(short_code):
    row = get_db().execute(
        "SELECT original_url FROM urls WHERE short_code = ?", (short_code,)
    ).fetchone()

    if row is None:
        return jsonify({"error": "Short URL not found"}), 404

    return redirect(row["original_url"], code=302)


init_db()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
