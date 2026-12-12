"""Shared SEO helpers for keyword-led business category pages and listing profiles.

The business tree mirrors a common local-directory URL layout:
  business/                              all categories (home services live here)
  business/<group>/<service>-huntsville-alabama/
  food/<dish>-huntsville-alabama/
  directory/<slug>/                      one page per business location
"""
from html import escape as e
import json
from pathlib import Path
import re

from site_config import BASE_URL

ROOT = Path(__file__).resolve().parents[1]
SITE_NAME = "All About Huntsville & Madison County"
MANIFEST = ROOT / "business" / "categories.json"
PATH = re.compile(r"^(?:[a-z0-9]+(?:-[a-z0-9]+)*/)+$")
ADDRESS = re.compile(r"^(?P<street>.+), (?P<city>[A-Za-z .]+), AL(?: (?P<zip>\d{5}))?$")
DEFAULT_TYPE = {
    "Food & drink": "Restaurant",
    "Home services": "HomeAndConstructionBusiness",
    "Local shops": "Store",
    "Health & wellness": "LocalBusiness",
    "Arts & learning": "LocalBusiness",
    "Outdoors": "Park",
}


def load_manifest(root=ROOT):
    data = json.loads((root / "business" / "categories.json").read_text(encoding="utf-8"))
    groups = {g["key"]: g for g in data["groups"]}
    seen = set()
    for item in [*data["groups"], *data["cities"], *data["categories"]]:
        path = item.get("hub") or item["path"]
        if not PATH.fullmatch(path) or path in seen:
            raise ValueError(f"Invalid or repeated business path: {path}")
        seen.add(path)
    for c in data["categories"]:
        if c["group"] not in groups:
            raise ValueError(f"{c['path']}: unknown group {c['group']}")
    return data


def absolute(path):
    return BASE_URL + path


def prefix(path):
    """Relative prefix from a page directory such as business/plumber/ back to the site root."""
    return "../" * path.count("/")


def guide_paths(root=ROOT):
    """Map comparison guide slug -> business category path."""
    return {c["guide"]: c["path"] for c in load_manifest(root)["categories"]}


def categories_for(slug, guides, root=ROOT):
    """Business categories whose comparison guide links this listing."""
    by_guide = {g["slug"]: g for g in guides}
    out = []
    for c in load_manifest(root)["categories"]:
        g = by_guide.get(c["guide"])
        if g and any(branch == slug for pick in g["picks"] for branch, _ in pick[-1]):
            out.append(c)
    return out


def postal(address, city=None):
    if address:
        m = ADDRESS.fullmatch(address)
        if not m:
            return {"@type": "PostalAddress", "streetAddress": address, "addressRegion": "AL", "addressCountry": "US"}
        out = {"@type": "PostalAddress", "streetAddress": m["street"], "addressLocality": m["city"],
               "addressRegion": "AL", "addressCountry": "US"}
        if m["zip"]:
            out["postalCode"] = m["zip"]
        return out
    if city:
        return {"@type": "PostalAddress", "addressLocality": city, "addressRegion": "AL", "addressCountry": "US"}
    return None


def business_entity(r, schema_type):
    p = r.get("profile", {})
    item = {"@type": schema_type, "@id": absolute(f'directory/{r["slug"]}/#business'), "name": r["name"],
            "url": absolute(f'directory/{r["slug"]}/'), "description": r["summary"], "sameAs": r["source"]}
    if p.get("phone"):
        item["telephone"] = "+1-" + p["phone"]
    address = postal(p.get("address"), r["visit_city"])
    if address:
        item["address"] = address
    served = r.get("service_cities") or ([r["visit_city"]] if r["visit_city"] else [])
    if served:
        item["areaServed"] = [{"@type": "City", "name": f"{c}, AL"} for c in served]
    return item


def schema_type(r, guides, root=ROOT):
    types = {c["schema"] for c in categories_for(r["slug"], guides, root)}
    return types.pop() if len(types) == 1 else DEFAULT_TYPE[r["category"]]


def crumbs(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": name, **({"item": absolute(path)} if path is not None else {})}
        for i, (name, path) in enumerate(trail, 1)]}


def json_ld(graph):
    text = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + text.replace("</", "<\\/") + "</script>"


def social(title, desc, path, kind="website"):
    return (f'<link rel="canonical" href="{e(absolute(path))}">'
            f'<meta property="og:type" content="{kind}"><meta property="og:site_name" content="{e(SITE_NAME)}">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{e(absolute(path))}"><meta property="og:locale" content="en_US">'
            '<meta name="twitter:card" content="summary">')


SEO_BLOCK = re.compile(r"<!-- seo:start -->[\s\S]*?<!-- seo:end -->")


def set_seo(doc, block):
    """Insert or replace the generated SEO block at the end of <head>."""
    doc = SEO_BLOCK.sub("", doc)
    if doc.count("</head>") != 1:
        raise ValueError("Expected a single </head>")
    return doc.replace("</head>", f"<!-- seo:start -->{block}<!-- seo:end --></head>", 1)


def profile_seo(r, guides, root=ROOT):
    """Canonical, social tags and LocalBusiness + BreadcrumbList data for a listing profile."""
    path = f'directory/{r["slug"]}/'
    cats = categories_for(r["slug"], guides, root)
    trail = [("Home", ""), ("Businesses", "business/")]
    if cats:
        trail.append((cats[0]["label"], cats[0]["path"]))
    trail.append((r["name"], None))
    entity = business_entity(r, schema_type(r, guides, root))
    page = {"@type": "WebPage", "@id": absolute(path), "url": absolute(path), "name": r["name"],
            "about": {"@id": entity["@id"]}, "breadcrumb": {"@id": absolute(path) + "#breadcrumb"},
            "isPartOf": {"@id": BASE_URL + "#website"}}
    trail_data = crumbs(trail)
    trail_data["@id"] = absolute(path) + "#breadcrumb"
    return social(r["name"], r["summary"], path) + json_ld([page, entity, trail_data])
