"""Render complete static profiles and shared links back to browsable specialties."""
from datetime import date
from pathlib import Path
from urllib.parse import urlencode
import re

from directory_records import CATEGORIES, e, fill, place_label, places, ROOT
from site_navigation import apply_navigation
from business_pages import categories_for, profile_seo, set_seo

ART = {"pizza", "books", "plumbing", "museums"}
PHOTO = (
    "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9f/Huntsville_Art_Museum_-_front_fa%C3%A7ade_and_stairs_2023.jpg/960px-Huntsville_Art_Museum_-_front_fa%C3%A7ade_and_stairs_2023.jpg",
    "https://commons.wikimedia.org/wiki/File:Huntsville_Art_Museum_-_front_fa%C3%A7ade_and_stairs_2023.jpg",
)


def image(key):
    if key == "art-museum-photo":
        return (f'<figure class="photo"><img src="{e(PHOTO[0])}" width="960" height="720" alt="Main steps and facade of the Huntsville Museum of Art">'
                f'<figcaption><a href="{e(PHOTO[1])}">Huntsville Museum of Art, 2023</a> by American Diabetio, '
                '<a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Resized.</figcaption></figure>')
    if key not in ART:
        raise ValueError(f"Unknown directory art: {key}")
    return (f'<figure class="photo"><img src="../../assets/directory-{key}.svg" width="480" height="235" alt="">'
            '<figcaption>Original category illustration.</figcaption></figure>')


def tel(number):
    if not re.fullmatch(r"[2-9][0-9]{2}-[2-9][0-9]{2}-[0-9]{4}", number):
        raise ValueError(f"Expect a formatted US phone number: {number}")
    return "tel:+1" + number.replace("-", "")


def directions(address):
    return "https://www.google.com/maps/dir/?" + urlencode({"api": "1", "destination": address})


def profile_document(r):
    p = r["profile"]
    stamp = date.fromisoformat(p["checked"]).isoformat()
    parent = CATEGORIES[r["category"]]
    address, phone = p.get("address"), p.get("phone")
    if bool(address) != bool(r["visit_city"]):
        raise ValueError(f"{r['slug']}: visit addresses are for physical locations, not service areas")
    route = f'<a class="dir-chip" href="{e(directions(address))}">Get directions</a>' if address else ""
    call = f'<a href="{tel(phone)}">{e(phone)}</a>' if phone else ""
    actions = f'<a class="dir-chip" href="{e(r["source"])}">Official website</a>{route}'
    if phone:
        actions += f'<a class="dir-chip" href="{tel(phone)}">Call {e(phone)}</a>'
    detail = ""
    if p.get("details"):
        label, url = p["details"]
        detail = f'<p><a href="{e(url)}">{e(label)}</a></p>'
    facts = ([("Address", e(address))] if address else [("Service area", e(" and ".join(places(r))))])
    facts += ([("Phone", call)] if phone else [])
    facts += [("Before you go" if address else "Before booking",
               f'<a href="{e(r["source"])}">{"Check current hours and details" if address else "Confirm coverage and availability"}</a>')]
    data = "".join(f'<dt>{label}</dt><dd>{value}</dd>' for label,value in facts)
    doc = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="description" content="{e(r["summary"])}"><title>{e(r["name"])} | {e(place_label(r))}, AL | All About Huntsville &amp; Madison County</title>'
        '<link rel="stylesheet" href="../../assets/editorial.css"><link rel="stylesheet" href="../../assets/directory-browse.css"></head>'
        '<body class="dir-detail"><a class="skip" href="#main">Skip to content</a><header>Local directory</header><main id="main">'
        '<section class="hero"><div class="wrap"><div>'
        f'<p class="kicker">{e(place_label(r))} · {e(r["category"])}</p><h1>{e(r["name"])}</h1><p>{e(r["summary"])}</p>'
        f'<div class="dir-actions">{actions}</div></div>{image(p["art"])}</div></section>'
        '<section class="section wrap" aria-label="Listing details">'
        f'<div class="dir-facts"><dl aria-label="Contact and location">{data}</dl><article><h2>{"Plan your visit" if address else "Plan your service call"}</h2>'
        f'<p>{e(p["tip"])}</p>{detail}</article></div><p class="meta" style="margin-top:1rem">Details checked {stamp} against the official site.</p></section>'
        '<!-- directory:keep-browsing:start --><!-- directory:keep-browsing:end -->'
        '</main><footer class="wrap foot">All About Huntsville &amp; Madison County · Local directory</footer></body></html>\n'
    )
    return apply_navigation(doc, Path("directory")/r["slug"]/"index.html")


def related(r, guides):
    slug = r["slug"]
    links = [(g["slug"],g.get("browse_label",g["h1"])) for g in guides
             if any(branch == slug for pick in g["picks"] for branch,_ in pick[-1])]
    business = "".join(f'<a class="dir-chip" href="../../{e(c["path"])}">{e(c["h1"])}</a>' for c in categories_for(slug, guides))
    links.append((CATEGORIES[r["category"]], r["category"]))
    links += [(city.lower(),city+" directory") for city in places(r)]
    items = "".join(f'<a class="dir-chip" href="../{e(path)}/">{e(label)}</a>' for path,label in links)
    return ('<nav class="wrap dir-continue" aria-label="Browse related directory pages">'
            f'<h2>Explore more nearby</h2><div class="dir-actions">{business}{items}<a href="../../business/">Business directory</a><a href="../#all-listings">All listings</a></div></nav>')


def profiles(directory, raw_rows, guides):
    for r in raw_rows:
        path = directory / r["slug"] / "index.html"
        if "profile" in r:
            doc = profile_document(r)
        else:
            doc = path.read_text(encoding="utf-8")
            if "assets/directory-browse.css" not in doc:
                doc = doc.replace("</head>", '<link rel="stylesheet" href="../../assets/directory-browse.css"></head>', 1)
            if "<!-- directory:keep-browsing:start -->" not in doc:
                if doc.count("</main>") != 1:
                    raise ValueError(f"Expected a single main in {path.relative_to(ROOT)}")
                doc = doc.replace("</main>", '<!-- directory:keep-browsing:start --><!-- directory:keep-browsing:end --></main>', 1)
        doc = set_seo(fill(doc, "keep-browsing", related(r, guides)), profile_seo(r, guides))
        yield path, apply_navigation(doc, path.relative_to(ROOT))
