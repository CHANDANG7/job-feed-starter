from app import app
from jobfeed.feed import fresher_feed, load, normalize_city, search


def test_search_filters_city_role_and_sorts_newest_first():
    jobs = load("data/jobs.json")
    results = search(jobs, city="Pune", role_contains="analyst")
    assert len(results) > 0
    assert all(j["city"] == "Pune" for j in results)
    assert all("analyst" in j["title"].lower() for j in results)
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)


def test_search_normalizes_city_aliases_and_respects_fresher_only():
    sample = [
        {
            "id": "1",
            "title": "Backend Engineer",
            "company": "Alpha",
            "city": "bangalore",
            "experience": "1-3 years",
            "posted_on": "2026-11-10",
            "url": "https://x/1",
        },
        {
            "id": "2",
            "title": "Backend Engineer",
            "company": "Beta",
            "city": "Bengaluru",
            "experience": "3-5 years",
            "posted_on": "2026-11-25",
            "url": "https://x/2",
        },
    ]
    fresher = search(sample, city="Bengaluru", fresher_only=True)
    assert [j["id"] for j in fresher] == ["1"]
    assert fresher[0]["city"] == "Bengaluru"

    all_levels = search(sample, city="bangalore", fresher_only=False)
    assert [j["id"] for j in all_levels] == ["2", "1"]


def test_fresher_feed_dedupes_city_aliases():
    jobs = load("data/jobs.json")
    cleaned = fresher_feed(jobs)
    keys = {(j["company"].lower(), j["title"].lower(), normalize_city(j["city"]).lower()) for j in cleaned}
    assert len(cleaned) == len(keys)


def test_api_get_jobs_and_frontend():
    client = app.test_client()

    resp = client.get("/jobs?city=Pune&q=analyst")
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) > 0
    assert all(item["city"] == "Pune" for item in data)
    assert all("analyst" in item["title"].lower() for item in data)
    dates = [item["posted_on"] for item in data]
    assert dates == sorted(dates, reverse=True)

    all_resp = client.get("/jobs?fresher_only=false")
    assert all_resp.status_code == 200
    assert len(all_resp.get_json()) == 231

    root = client.get("/")
    assert root.status_code == 200
    assert b"Pehla Kadam" in root.data

    health = client.get("/health")
    assert health.status_code == 200
    assert health.get_json() == {"status": "ok"}
