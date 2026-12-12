#!/usr/bin/env python3
"""Check business category pages: URLs, canonical tags, structured data, listing links and sitemap."""
import json
from pathlib import Path
import re
from business_pages import absolute, load_manifest

ROOT = Path(__file__).resolve().parents[1]
data = load_manifest()
guides = {g["slug"]: g for g in json.loads((ROOT / "directory/editor-picks.json").read_text(encoding="utf-8"))["guides"]}
sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")


def graph(html):
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    assert len(blocks) == 1, "expected one JSON-LD block"
    return {node["@type"]: node for node in json.loads(blocks[0])["@graph"]}


def read(path):
    return (ROOT / path / "index.html").read_text(encoding="utf-8")


paths = ["business/", *(g["hub"] for g in data["groups"]), *(c["path"] for c in data["cities"]), *(c["path"] for c in data["categories"])]
for path in dict.fromkeys(paths):
    html = read(path)
    assert html.count("<h1>") == 1, path
    assert f'<link rel="canonical" href="{absolute(path)}">' in html, path
    assert f"<loc>{absolute(path)}</loc>" in sitemap, path
    nodes = graph(html)
    assert {"CollectionPage", "BreadcrumbList", "ItemList"} <= set(nodes), path
    crumbs = nodes["BreadcrumbList"]["itemListElement"]
    assert crumbs[0]["name"] == "Home" and "item" not in crumbs[-1], path

for c in data["categories"]:
    html, g = read(c["path"]), guides[c["guide"]]
    nodes = graph(html)
    branches = [b for pick in g["picks"] for b, _ in pick[-1]]
    assert [x["item"]["url"] for x in nodes["ItemList"]["itemListElement"]] == [absolute(f"directory/{b}/") for b in branches], c["path"]
    assert re.findall(r'data-business="([^"]+)"', html) == [p[0] for p in g["picks"]], c["path"]
    for b in branches:
        assert f'directory/{b}/"' in html, (c["path"], b)
        profile = read(f"directory/{b}")
        assert c["path"] + '"' in profile, (b, "profile does not link back to category")
        assert "LocalBusiness" in profile or '"@type":"' in profile, b
    faqs = [*g["faqs"], *c.get("faq", [])]
    if faqs:
        assert [q["name"] for q in nodes["FAQPage"]["mainEntity"]] == [q for q, _ in faqs], c["path"]
    old = read(f'directory/{c["guide"]}')
    assert f'<link rel="canonical" href="{absolute(c["path"])}">' in old, c["guide"]
    assert f'<loc>{absolute("directory/" + c["guide"] + "/")}</loc>' not in sitemap, c["guide"]

for row in json.loads((ROOT / "directory/listings.json").read_text(encoding="utf-8")):
    html = read(f'directory/{row["slug"]}')
    nodes = graph(html)
    business = next(n for n in nodes.values() if n.get("@id", "").endswith("#business"))
    assert business["name"] == row["name"] and business["sameAs"] == row["source"], row["slug"]
    assert f'<link rel="canonical" href="{absolute("directory/" + row["slug"] + "/")}">' in html, row["slug"]

home = (ROOT / "index.html").read_text(encoding="utf-8")
assert '"SearchAction"' in home and 'href="./business/"' in home
assert 'href="../business/"' in (ROOT / "directory/index.html").read_text(encoding="utf-8")
print(f'{len(set(paths))} business pages and {len(data["categories"])} categories checked: canonical, schema, links, sitemap')
