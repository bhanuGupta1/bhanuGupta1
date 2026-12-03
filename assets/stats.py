"""Writes assets/stats.json from the GitHub GraphQL API. Needs GITHUB_TOKEN; PROFILE_USER defaults to bhanuGupta1."""
import json
import os
import urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } }
    public: repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    owned: repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false, first: 100, orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes { pushedAt languages(first: 10) { edges { size node { name } } } }
    }
  }
}
"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.load(resp)
    if body.get("errors") or not body.get("data", {}).get("user"):
        raise SystemExit(f"graphql error: {body.get('errors') or 'user not found'}")
    return body["data"]["user"]


def summarise(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    # shortcut: languages cover the 100 most recently pushed owned repos, page through if that ever matters.
    repos = user["owned"]["nodes"]
    sizes = Counter()
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] += edge["size"]
    total = sum(sizes.values()) or 1
    return {
        "contributions_year": cal["totalContributions"],
        "daily": [{"date": d["date"], "count": d["contributionCount"]}
                  for w in cal["weeks"] for d in w["contributionDays"]],
        "repos": user["public"]["totalCount"],
        "languages": [[name, round(100 * size / total, 1)] for name, size in sizes.most_common(5)],
        "last_push": repos[0]["pushedAt"] if repos else None,
    }


def get(url, token=None):
    headers = {"Authorization": f"bearer {token}"} if token else {}
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as resp:
        return json.load(resp)


def playwright(login, token):
    """Latest successful CI run; CI only runs Chromium, the three-browser figures are the documented local run."""
    base = f"https://api.github.com/repos/{login}/qa-portfolio-bhanu/actions"
    runs = get(f"{base}/workflows/playwright.yml/runs?status=success&per_page=1", token)["workflow_runs"]
    if not runs:
        raise SystemExit("no successful playwright run")
    job = get(f"{base}/runs/{runs[0]['id']}/jobs", token)["jobs"][0]
    start, end = (datetime.fromisoformat(job[k].replace("Z", "+00:00")) for k in ("started_at", "completed_at"))
    return {
        "ci": {"browser": "chromium", "date": runs[0]["created_at"], "job_seconds": int((end - start).total_seconds()),
               "url": runs[0]["html_url"]},
        "recorded": {"per_browser": 29, "browsers": 3, "total_minutes": 1.2},
    }


def weather():
    # Decorative: a failed fetch drops the readings instead of failing the profile build.
    url = ("https://api.open-meteo.com/v1/forecast?latitude=-36.85&longitude=174.76&timezone=Pacific%2FAuckland"
           "&current=temperature_2m,wind_speed_10m,weather_code,is_day&daily=sunrise,sunset&forecast_days=1")
    try:
        w = get(url)
    except OSError as err:
        print(f"weather skipped: {err}")
        return None
    c = w["current"]
    return {"time": c["time"], "temp_c": c["temperature_2m"], "wind_kmh": c["wind_speed_10m"],
            "code": c["weather_code"], "is_day": c["is_day"],
            "sunrise": w["daily"]["sunrise"][0], "sunset": w["daily"]["sunset"][0]}


if __name__ == "__main__":
    login, token = os.environ.get("PROFILE_USER") or "bhanuGupta1", os.environ["GITHUB_TOKEN"]
    stats = summarise(fetch(login, token))
    stats["playwright"] = playwright(login, token)
    stats["weather"] = weather()
    (Path(__file__).parent / "stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
