"""HTTP API and static host for the fresher job feed."""
import os
from pathlib import Path

from flask import Flask, jsonify, request, send_file

from jobfeed.feed import load, search

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "jobs.json"
INDEX_PATH = BASE_DIR / "index.html"

app = Flask(__name__)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    return response


def _parse_bool(value, default=True):
    if value is None:
        return default
    return value.strip().lower() not in {"false", "0", "no"}


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/jobs")
def get_jobs():
    """Return cleaned jobs matching filters, sorted newest first."""
    city = request.args.get("city")
    q = request.args.get("q")
    fresher_only = _parse_bool(request.args.get("fresher_only"), default=True)
    jobs = load(str(DATA_PATH))
    return jsonify(search(jobs, city=city, role_contains=q, fresher_only=fresher_only))


@app.get("/")
def serve_frontend():
    return send_file(INDEX_PATH, mimetype="text/html; charset=utf-8")


@app.get("/data/jobs.json")
def serve_jobs_json():
    return send_file(DATA_PATH, mimetype="application/json")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)
