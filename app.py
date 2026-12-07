"""HTTP API and static host for the fresher job feed."""
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from jobfeed.feed import load, search

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "jobs.json"
INDEX_PATH = BASE_DIR / "index.html"

app = FastAPI(title="Job Feed API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _get_jobs():
    return load(str(DATA_PATH))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/jobs")
def get_jobs(
    city: Optional[str] = Query(default=None, description="City name or alias"),
    q: Optional[str] = Query(default=None, description="Substring match on job title"),
    fresher_only: bool = Query(default=True, description="Filter to 0-1 yr / fresher roles"),
):
    """Return cleaned jobs matching filters, sorted newest first."""
    return search(_get_jobs(), city=city, role_contains=q, fresher_only=fresher_only)


@app.get("/")
def serve_frontend():
    return FileResponse(INDEX_PATH, media_type="text/html; charset=utf-8")


@app.get("/data/jobs.json")
def serve_jobs_json():
    return FileResponse(DATA_PATH, media_type="application/json")
