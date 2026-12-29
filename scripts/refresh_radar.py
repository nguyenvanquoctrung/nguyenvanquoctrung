"""Refresh a public-only project list without private repository credentials."""
import datetime as dt
import json
import re
import urllib.request
from pathlib import Path

OWNER = "nguyenvanquoctrung"
START, END = "<!-- RADAR:START -->", "<!-- RADAR:END -->"
ROOT = Path(__file__).resolve().parents[1]


def eligible(repo):
    name = repo.get("name", "")
    owner = repo.get("owner", {}).get("login", "")
    return (owner == OWNER and isinstance(name, str)
            and re.fullmatch(r"[A-Za-z0-9_.-]+", name)
            and name != OWNER and repo.get("private") is False
            and repo.get("visibility", "public") == "public"
            and repo.get("fork") is False and repo.get("archived") is False)


def radar(repos):
    rows = sorted((r for r in repos if eligible(r)),
                  key=lambda r: (r.get("pushed_at") or "", r["name"]), reverse=True)[:4]
    if not rows:
        return "[Browse public repositories](https://github.com/" + OWNER + "?tab=repositories)."
    lines = ["| Public repository | Last updated (UTC) |", "| :--- | :--- |"]
    for r in rows:
        name = r["name"]
        try:
            date = dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).date().isoformat()
        except (KeyError, TypeError, ValueError, AttributeError):
            date = "Not available"
        lines.append(f"| [{name}](https://github.com/{OWNER}/{name}) | {date} |")
    return "\n".join(lines)


def replace_block(readme, replacement):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise ValueError("Expected exactly one radar block.")
    head, tail = readme.split(START, 1)
    old, footer = tail.split(END, 1)
    if END in head:
        raise ValueError("Invalid marker order.")
    return head + START + "\n" + replacement + "\n" + END + footer


def fetch_public():
    # No Authorization header: GitHub exposes only publicly visible entries.
    result = []
    for page in range(1, 11):
        url = (f"https://api.github.com/users/{OWNER}/repos?type=owner"
               f"&sort=pushed&direction=desc&per_page=100&page={page}")
        request = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "Jeremie-Public-Profile-Radar",
        })
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.load(response)
        if not isinstance(data, list):
            raise ValueError("Unexpected API response.")
        result.extend(data)
        if len(data) < 100 or sum(bool(eligible(r)) for r in result) >= 4:
            return result
    return result


if __name__ == "__main__":
    path = ROOT / "README.md"
    current = path.read_text(encoding="utf-8")
    updated = replace_block(current, radar(fetch_public()))
    if updated != current:
        path.write_text(updated, encoding="utf-8")
