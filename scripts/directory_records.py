"""Load, validate, and render the reviewed directory records."""
from collections import Counter
from html import escape as e
import json
from pathlib import Path
import re
from urllib.parse import urlsplit, urlencode
from site_navigation import apply_navigation

ROOT = Path(__file__).resolve().parents[1]
CITY = ("Huntsville", "Madison")
CATEGORIES = {
    "Food & drink": "food-drink",
    "Home services": "home-services",
    "Local shops": "local-shops",
    "Health & wellness": "health-wellness",
    "Arts & learning": "arts-learning",
    "Outdoors": "outdoors",
}
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def read_records(root=ROOT):
    rows = json.loads((root / "directory/listings.json").read_text(encoding="utf-8"))
    return validate(rows, root)


def validate(rows, root=ROOT):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty directory listing array")
    seen = set()
    for r in rows:
        slug = r["slug"]
        if not SLUG.fullmatch(slug) or slug in seen or not (root / "directory" / slug / "index.html").is_file():
            raise ValueError(f"Invalid, duplicate or missing directory profile: {slug}")
        seen.add(slug)
        for key in ("name", "summary", "source", "source_label"):
            if not isinstance(r[key], str) or not r[key].strip():
                raise ValueError(f"{slug}: missing {key}")
        source = urlsplit(r["source"])
        if source.scheme != "https" or not source.hostname or source.username or source.password:
            raise ValueError(f"{slug}: expected a public HTTPS source")
        profile = r.get("profile")
        if profile and profile.get("details"):
            details = urlsplit(profile["details"][1])
            if details.scheme != "https" or not details.hostname or details.username or details.password:
                raise ValueError(f"{slug}: expected a public HTTPS detail link")
        visit = r["visit_city"]
        coverage = r.get("service_cities", [])
        if (r["category"] not in CATEGORIES or visit not in (None, *CITY) or not isinstance(coverage, list)
                or any(c not in CITY for c in coverage) or len(coverage) != len(set(coverage)) or not (visit or coverage)):
            raise ValueError(f"{slug}: invalid category, location or coverage")
    return sorted(rows, key=lambda r: (r["name"].casefold(), r["slug"]))


def places(r):
    return [c for c in CITY if c == r["visit_city"] or c in r.get("service_cities", [])]


def place_label(r):
    coverage = r.get("service_cities", [])
    actual = r["visit_city"]
    if actual:
        extra = [city for city in coverage if city != actual]
        return actual + (" · Also serves " + " & ".join(extra) if extra else "")
    return "Serves " + " & ".join(coverage)


def search_record(r):
    return {
        "path": f'directory/{r["slug"]}/', "title": r["name"], "summary": r["summary"], "kind": "Listing",
        "city": r["visit_city"] or "", "serviceCities": r.get("service_cities", []),
        "locationLabel": place_label(r), "keywords": r["category"] + " " + r.get("profile", {}).get("address", ""),
    }


def fill(page, key, fragment):
    start, end = f"<!-- directory:{key}:start -->", f"<!-- directory:{key}:end -->"
    if page.count(start) != 1 or page.count(end) != 1 or page.index(start) > page.index(end):
        raise ValueError(f"Missing or invalid directory content markers: {key}")
    return page[: page.index(start) + len(start)] + fragment + page[page.index(end):]


def card(r, topics=()):
    name, slug, category = e(r["name"]), e(r["slug"]), e(r["category"])
    cities = e("|".join(places(r)))
    profile = r.get("profile", {})
    loc = f'<p class="dir-address">{e(profile["address"])}</p>' if profile.get("address") else ""
    label = f'<p class="meta">{e(place_label(r))} · {category}</p>'
    if profile.get("address"):
        url = "https://www.google.com/maps/dir/?" + urlencode({"api": "1", "destination": profile["address"]})
        direct = f'<a href="{e(url)}" aria-label="Directions to {name}">Directions</a>'
    elif profile.get("phone"):
        phone = profile["phone"]
        direct = f'<a href="tel:+1{phone.replace("-", "")}" aria-label="Call {name}">Call</a>'
    else:
        direct = f'<a href="{e(r["source"])}" aria-label="Official website for {name}">Website</a>'
    return (f'<li class="entry" id="{slug}" data-cities="{cities}" data-category="{category}" data-topics="{e(" ".join(topics))}">'
            f'<div>{label}<h3><a href="./{slug}/">{name}</a></h3><p>{e(r["summary"])}</p>{loc}</div>'
            f'<div class="dir-actions"><a class="dir-main-action" href="./{slug}/" aria-label="Full listing for {name}">Full listing</a>{direct}</div></li>')



def summary_count(n):
    return f'{n} listing{"s" if n != 1 else ""}'


def render_main(page, rows, guides=()):
    city = Counter(c for row in rows for c in places(row))
    category = Counter(r["category"] for r in rows)

    def options(values, counts, label):
        return f'<option value="">All {label}</option>' + "".join(
            f'<option value="{e(v)}">{e(v)} ({counts[v]})</option>' for v in values
        )

    page = fill(page, "cities", options(CITY, city, "cities"))
    page = fill(page, "categories", options(CATEGORIES, category, "categories"))
    page = fill(page, "count", f'<p id="filter-status" role="status">{summary_count(len(rows))}</p>')
    topics = {r["slug"]: [] for r in rows}
    for g in guides:
        for p in g["picks"]:
            for branch, _ in p[-1]:
                if branch in topics:
                    topics[branch].append(g.get("browse_label", g["h1"]))
    return fill(page, "cards", '\n<ul class="dir-grid" aria-label="Directory listings">\n' + "\n".join(card(r, topics[r["slug"]]) for r in rows) + '\n</ul>\n')


def render_city(page, city, rows):
    for cat, key in CATEGORIES.items():
        local = [r for r in rows if r["category"] == cat and city in places(r)]
        items = []
        for r in local:
            note = "" if r["visit_city"] == city else " <small>(serves this city)</small>"
            items.append(f'<li><a href="../{e(r["slug"])}/">{e(r["name"])}</a>{note}</li>')
        fragment = "<ul>" + "".join(items) + "</ul>" if items else "<p>No listings in this category yet.</p>"
        page = fill(page, key, fragment)
    return page


BROWSE_GROUPS = {
    "Eat & drink": {"food-drink"},
    "Go out": {"outdoors", "arts-learning", "local-shops"},
    "Find local help": {"home-services", "health-wellness"},
}


def render_comparisons(page, guides):
    grouped = {group: [] for group in BROWSE_GROUPS}
    fallback = []
    seen = set()
    for g in guides:
        slug = g["slug"]
        if not SLUG.fullmatch(slug) or slug in seen:
            raise ValueError(f"Invalid or duplicate comparison link: {slug}")
        seen.add(slug)
        parent = g.get("parent", ["food-drink"])[0]
        group = next((title for title, parents in BROWSE_GROUPS.items() if parent in parents), None)
        target = grouped[group] if group else fallback
        target.append((g.get("browse_label", g["h1"]), slug, g.get("browse_note", g["desc"])))
    if fallback:
        grouped["More local guides"] = fallback
    if not seen:
        return fill(fill(page, "comparison-guides", ""), "comparison-jump", "")

    blocks = []
    for title, items in grouped.items():
        if not items:
            continue
        lines = "".join(
            f'<li><a href="./{e(slug)}/">{e(label)}</a><p>{e(note)}</p></li>'
            for label, slug, note in sorted(items, key=lambda r: (r[0].casefold(), r[1]))
        )
        blocks.append(f'<div class="comparison-group"><h3>{e(title)}</h3><ul>{lines}</ul></div>')
    section = ('<section class="comparison-section" id="comparison-guides" aria-labelledby="comparison-heading">'
               '<h2 id="comparison-heading">Compare local picks</h2>'
               '<p>Start with what you want to do. Each guide compares four places or providers.</p>'
               f'<div class="comparison-grid">{"".join(blocks)}</div></section>')
    return fill(fill(page, "comparison-guides", section), "comparison-jump",
                '<li><a href="#comparison-guides">Compare local picks</a></li>')

def render_spotlight(page, guides):
    featured = (("pizza", "pizza"), ("plumbers", "plumbing"), ("bookstores", "books"), ("museums", "museums"))
    by_slug = {g["slug"]: g for g in guides}
    cards = []
    for slug, art in featured:
        if slug not in by_slug:
            continue
        g = by_slug[slug]
        name = e(g["browse_label"])
        cards.append(f'<li class="entry"><img src="../assets/directory-{art}.svg" width="480" height="235" alt="">'
                     f'<div><p class="meta">Four local options</p><h3><a href="./{slug}/">{name}</a></h3>'
                     f'<p>{e(g["browse_note"])}</p></div></li>')
    fragment = ('<section class="dir-spotlight" aria-labelledby="spotlight-heading"><h2 id="spotlight-heading">Start with a specialty</h2>'
                '<p>Compare four options, then open a listing for practical details.</p><ul class="dir-grid">'
                + "".join(cards) + '</ul></section>') if cards else ""
    return fill(page, "spotlight", fragment)


def render_parent(page, category, slug, guides, rows):
    matches = [(g["slug"], g.get("browse_label", g["h1"])) for g in guides if g.get("parent", ["food-drink"])[0] == slug]
    links = "".join(f'<a class="dir-chip" href="../{e(path)}/">{e(label)}</a>' for path,label in sorted(matches, key=lambda x: x[1].casefold()))
    query = urlencode({"category": category})
    members = [r for r in rows if r["category"] == category]
    listing = "".join(f'<li><a href="../{e(r["slug"])}/">{e(r["name"])}</a> <small>{e(place_label(r))}</small></li>' for r in members)
    territory = f'<ul class="dir-category-members">{listing}</ul>' if members else "<p>No listings in this category yet.</p>"
    fragment = (f'<section class="wrap dir-continue" aria-labelledby="explore-directory-category"><h2 id="explore-directory-category">Explore this category</h2>'
                f'<div class="dir-actions">{links}<a href="../?{e(query)}#all-listings">Filter the full directory</a></div>'
                f'<h3>{e(category)} listings ({len(members)})</h3>{territory}</section>')
    if "assets/directory-browse.css" not in page:
        page = page.replace("</head>", '<link rel="stylesheet" href="../../assets/directory-browse.css"></head>', 1)
    if "<!-- directory:parent-browse:start -->" not in page:
        page = page.replace("</main>", '<!-- directory:parent-browse:start --><!-- directory:parent-browse:end --></main>', 1)
    return apply_navigation(fill(page, "parent-browse", fragment), Path("directory")/slug/"index.html")
