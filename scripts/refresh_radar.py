"""Refresh a public-only project list without private repository credentials."""
import datetime as dt
from collections import Counter
from html import escape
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


def unique_public(repos):
    return list({r["name"]: r for r in repos if eligible(r)}.values())


def metric_svg(repos):
    rows = unique_public(repos)
    stars = sum(max(0, r["stargazers_count"]) for r in rows
                if type(r.get("stargazers_count")) is int)
    langs = Counter(r["language"] for r in rows
                    if isinstance(r.get("language"), str) and r["language"].strip())
    # Distinct languages and per-repository labels, not bytes of code.
    categories = sorted(langs.items(), key=lambda row: (-row[1], row[0].casefold(), row[0]))[:3]
    other = len(rows) - sum(n for _, n in categories)
    if other:
        categories.append(("Other / unclassified", other))
    figures = [(len(rows), "PUBLIC NON-FORK REPOS"), (stars, "STARS RECEIVED"),
               (len(langs), "PRIMARY LANGUAGES")]
    groups = []
    for i, (value, label) in enumerate(figures):
        x = 40 + i * 320
        groups.append(f'<text x="{x}" y="106" fill="#f1f5f9" font-size="38" font-weight="700">{value}</text>'
                      f'<text x="{x}" y="132" font-size="13" fill="#b2c4d3">{label}</text>')
    colors = ["#58c5e2", "#e6b16a", "#8ac49b", "#617689"]
    current = 40
    for i, (label, count) in enumerate(categories):
        width = 920 * count / len(rows)
        color = colors[i]
        groups.append(f'<rect x="{current:.1f}" y="174" width="{width:.1f}" height="12" fill="{color}"/>')
        x = 40 + i * 240
        safe_label = escape(label if len(label) <= 22 else label[:19] + "...")
        groups.append(f'<circle cx="{x+5}" cy="210" r="5" fill="{color}"/>'
                      f'<text x="{x+17}" y="215" font-size="14" fill="#c7d9e3">{safe_label} · {count}</text>')
        current += width
    if not rows:
        groups.append('<text x="40" y="210" font-size="16" fill="#b2c4d3">No matching public repositories</text>')
    content = "".join(groups)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 243" role="img" '
            'aria-labelledby="metrics-title metrics-desc"><title id="metrics-title">Public project metrics</title>'
            f'<desc id="metrics-desc">{len(rows)} public repositories, {stars} stars received, {len(langs)} primary languages</desc>'
            '<rect x="1" y="1" width="998" height="241" rx="12" fill="#111e2d" stroke="#395065" stroke-width="2"/>'
            '<g font-family="Arial,sans-serif">'
            '<text x="40" y="39" fill="#77c9de" font-size="17" font-weight="700">PUBLIC REPOSITORY OVERVIEW</text>'
            '<path d="M40 53H960M40 148H960M340 67V139M660 67V139" stroke="#395065" fill="none"/>'
            '<text x="40" y="165" fill="#adc3d2" font-size="12">PRIMARY LANGUAGE PER REPOSITORY</text>'
            + content + '</g></svg>\n')


def public_activity(repos):
    rows = sorted(unique_public(repos),
                  key=lambda r: (r.get("pushed_at") or "", r["name"]), reverse=True)[:4]
    result=[]
    for r in rows:
        try:
            date = dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).date().isoformat()
        except (KeyError, TypeError, ValueError, AttributeError):
            date="Not available"
        result.append({"name":r["name"],"date":date,"url":f"https://github.com/{OWNER}/{r['name']}"})
    return result


def radar(repos):
    rows = sorted(unique_public(repos),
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
        if len(data) < 100:
            return result
    raise RuntimeError("Public repository pagination exceeded safety limit; no partial update.")


if __name__ == "__main__":
    path = ROOT / "README.md"
    current = path.read_text(encoding="utf-8")
    repos = fetch_public()
    updated = replace_block(current, radar(repos))
    svg_path = ROOT / "assets" / "public-metrics.svg"
    svg_path.write_text(metric_svg(repos), encoding="utf-8")
    activity_path=ROOT / "portfolio" / "public-activity.json"
    activity_path.write_text(json.dumps(public_activity(repos),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if updated != current:
        path.write_text(updated, encoding="utf-8")
