# Notes
- **What broke:** `normalize_city` looked up `CITY_ALIASES` before lowercasing, `min_years` took `nums[-1]` instead of `min(...)` (dropping `0-2 yrs` and `1-3 years`), and `dedupe` was case-sensitive without normalizing city aliases.
- **What changed (core):** Fixed `normalize_city`, `min_years`, and `dedupe` in `jobfeed/feed.py` keeping all original function names and `tests/test_feed.py` untouched; added `search(jobs, city=None, role_contains=None, fresher_only=True)` sorted newest first.
- **What changed (backend & frontend):** Added Flask `GET /jobs` (`app.py`) and a mobile-first page (`index.html`) with city filter + search box using `/jobs` or falling back to `data/jobs.json` for static hosts.
- **What I threw away / limits:** Switched from FastAPI/uvicorn to Flask to avoid Windows App Control blocking `ujson`'s `.pyd` DLL; skipped a JS build pipeline for zero-build HTML/CSS/JS; kept `Senior`-titled rows labeled `Fresher`/`Internship` per `experience` rules.
