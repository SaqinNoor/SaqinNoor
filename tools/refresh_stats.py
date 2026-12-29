#!/usr/bin/env python3
"""Refresh the live GitHub numbers used by the generated cards.

Fetches public repo count, stars, language bytes and the last 12 months of
contributions for SaqinNoor, then writes:
    tools/github_snapshot.json   (stats + languages cards)
    tools/contributions.json     (heatmap card)

Run after this script:
    python3 tools/generate_assets.py

Auth: uses GITHUB_TOKEN / GH_TOKEN if set, otherwise falls back to
`gh auth token`. In GitHub Actions the default GITHUB_TOKEN is enough
(read-only public data, same-repo push via the workflow's permissions).
"""

from __future__ import annotations

import collections
import datetime
import json
import os
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
LOGIN = "SaqinNoor"

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      nodes {
        name
        stargazerCount
        languages(first: 15, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date contributionCount }
        }
      }
    }
  }
}
"""


def token() -> str:
    value = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if value:
        return value
    return subprocess.check_output(["gh", "auth", "token"], text=True, stderr=subprocess.DEVNULL).strip()


def graphql(query: str, variables: dict) -> dict:
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={
            "Authorization": f"bearer {token()}",
            "Content-Type": "application/json",
            "User-Agent": "saqin-profile-readme-refresh",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise SystemExit(f"GitHub GraphQL error: {payload['errors']}")
    return payload["data"]


def main() -> None:
    user = graphql(QUERY, {"login": LOGIN})["user"]

    # The profile repo itself only holds README assets; leave it out of the
    # repo count and language bytes so it does not skew the numbers.
    repos = [repo for repo in user["repositories"]["nodes"] if repo["name"] != LOGIN]
    public_repos = len(repos)
    stars = sum(repo["stargazerCount"] for repo in repos)

    bytes_by_language: collections.Counter[str] = collections.Counter()
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            bytes_by_language[edge["node"]["name"]] += edge["size"]
    total_bytes = sum(bytes_by_language.values()) or 1
    top = bytes_by_language.most_common(7)
    languages = [[name, round(size * 100.0 / total_bytes, 1)] for name, size in top]

    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = [
        [[day["date"], day["contributionCount"]] for day in week["contributionDays"]]
        for week in calendar["weeks"]
    ]
    days = [day for week in weeks for day in week]
    active_days = sum(1 for _, count in days if count > 0)

    snapshot = {
        "login": LOGIN,
        "captured_on": days[-1][0],
        "public_repos": public_repos,
        "stars": stars,
        "since": user["createdAt"][:4],
        "total_contributions": calendar["totalContributions"],
        "active_days": active_days,
        "first_day": days[0][0],
        "last_day": days[-1][0],
        "languages": languages,
    }
    (TOOLS / "github_snapshot.json").write_text(
        json.dumps(snapshot, indent=2) + "\n", encoding="utf-8"
    )
    (TOOLS / "contributions.json").write_text(
        json.dumps({"total": calendar["totalContributions"], "weeks": weeks}, separators=(",", ":")),
        encoding="utf-8",
    )

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(f"{stamp}: {public_repos} repos, {stars} stars, {snapshot['total_contributions']} contributions, {len(languages)} languages")


if __name__ == "__main__":
    main()
