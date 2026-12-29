"""Build the offline portfolio from explicitly curated public-facing content."""
import argparse
import base64
import json
import re
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
APPROVED_PRIVATE_IDS = {"math", "visual"}
APPROVED_PRIVATE_NAMES = {"math": {"vi": "Bách khoa Toán học 3.7.0", "en": "Mathematics Encyclopedia 3.7.0"},
                          "visual": {"vi": "VisualChips", "en": "VisualChips"}}
PUBLIC_LINKS = {"https://github.com/nguyenvanquoctrung/visual-chip3d-cdn", "https://github.com/nguyenvanquoctrung/Build-Wrt",
                "https://github.com/nguyenvanquoctrung/UptimeFlare", "https://github.com/nguyenvanquoctrung/Adblock"}
PROFILE_LINKS = {"https://github.com/nguyenvanquoctrung", "https://jeremienguyen.blogspot.com", "https://orcid.org/0009-0000-3107-1117"}
MARKER_START, MARKER_END = "<!-- FOCUS:START -->", "<!-- FOCUS:END -->"


def validate(catalog, activity):
    ids = set()
    private_ids = set()
    for p in catalog["projects"]:
        if p["id"] in ids:
            raise ValueError("Duplicate project ID")
        ids.add(p["id"])
        if p["visibility"] == "private":
            private_ids.add(p["id"])
            if p["id"] not in APPROVED_PRIVATE_IDS or p["name"] != APPROVED_PRIVATE_NAMES[p["id"]] or "url" in p:
                raise ValueError("Private display must use pre-approved names, without repository URL")
            if any("http" in p["description"][lang] for lang in ("vi", "en")):
                raise ValueError("Private summary must not contain links")
        elif p["visibility"] != "public" or p.get("url") not in PUBLIC_LINKS:
            raise ValueError("Unapproved project URL")
    if private_ids != APPROVED_PRIVATE_IDS:
        raise ValueError("Unexpected private showcase selection")
    for link in catalog["links"]:
        if link["url"] not in PROFILE_LINKS:
            raise ValueError("Unapproved profile link")
    for item in activity:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", item["name"]):
            raise ValueError("Invalid public repository name")
        if item["url"] != "https://github.com/nguyenvanquoctrung/" + item["name"]:
            raise ValueError("Unexpected activity URL")
        if item["date"] != "Not available" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", item["date"]):
            raise ValueError("Invalid activity date")
    if len(activity)>4:
        raise ValueError("Activity list limit")


def svg_uri(path):
    raw = path.read_bytes()
    node = ET.fromstring(raw)
    if node.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("Expected SVG")
    for e in node.iter():
        if e.tag.rsplit("}",1)[-1].lower() in {"script","foreignobject"}:
            raise ValueError("Active SVG element")
        if any(k.rsplit("}",1)[-1].lower().startswith("on") for k in e.attrib):
            raise ValueError("SVG event handler")
    return "data:image/svg+xml;base64," + base64.b64encode(raw).decode("ascii")


def build(catalog, activity, template, asset_root):
    validate(catalog, activity)
    desc=ET.parse(asset_root/"public-metrics.svg").getroot().find("{http://www.w3.org/2000/svg}desc")
    match=re.fullmatch(r"(\d+) public repositories, (\d+) stars received, (\d+) primary languages",desc.text if desc is not None else "")
    if not match:
        raise ValueError("Missing public metrics summary")
    metrics=[int(x) for x in match.groups()]
    safe_json=json.dumps({"catalog":catalog,"activity":activity,"metrics":metrics},ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return (template.replace("__DATA__",safe_json)
            .replace("__METRICS__",svg_uri(asset_root/"public-metrics.svg"))
            .replace("__SNAKE_DARK__",svg_uri(asset_root/"snake-dark.svg"))
            .replace("__SNAKE_LIGHT__",svg_uri(asset_root/"snake-light.svg")))


def update_readme(md,catalog):
    if md.count(MARKER_START)!=1 or md.count(MARKER_END)!=1:
        raise ValueError("Invalid focus markers")
    l,rest=md.split(MARKER_START,1)
    if MARKER_END in l:
        raise ValueError("Invalid marker order")
    _,r=rest.split(MARKER_END,1)
    lines=["| Project | Focus | Status |","| :--- | :--- | :--- |"]
    for p in catalog["projects"]:
        if p["visibility"]=="private":
            for s in (p["name"]["en"],p["description"]["en"]):
                if "|" in s or "\n" in s:
                    raise ValueError("Escape markdown cell")
            lines.append(f"| **{p['name']['en']}** | {p['description']['en']} | Private · In development |")
    return l+MARKER_START+"\n"+"\n".join(lines)+"\n"+MARKER_END+r


def files(root=ROOT):
    catalog=json.loads((root/"portfolio/catalog.json").read_text(encoding="utf-8"))
    activity=json.loads((root/"portfolio/public-activity.json").read_text(encoding="utf-8"))
    html=build(catalog,activity,(root/"portfolio/template.html").read_text(encoding="utf-8"),root/"assets")
    md=update_readme((root/"README.md").read_text(encoding="utf-8"),catalog)
    return html,md


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    html,md=files()
    outputs={ROOT/"docs/index.html":html,ROOT/"README.md":md}
    for p,s in outputs.items():
        if args.check:
            if not p.exists() or p.read_text(encoding="utf-8")!=s:
                raise SystemExit(f"Rebuild required: {p.name}")
        else:
            p.write_text(s,encoding="utf-8")
    print("Portfolio verified" if args.check else "Portfolio generated")
