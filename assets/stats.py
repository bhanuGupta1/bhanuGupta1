"""Writes assets/stats.json from the GitHub GraphQL API. Needs GITHUB_TOKEN; PROFILE_USER defaults to bhanuGupta1."""
import json
import os
import urllib.request
from collections import Counter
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


if __name__ == "__main__":
    stats = summarise(fetch(os.environ.get("PROFILE_USER") or "bhanuGupta1", os.environ["GITHUB_TOKEN"]))
    (Path(__file__).parent / "stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
