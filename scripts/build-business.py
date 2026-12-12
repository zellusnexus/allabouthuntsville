#!/usr/bin/env python3
"""Generate keyword-led business directory pages: a hub, group hubs, city hubs and category pages.

Each category page reuses a reviewed four-business comparison (directory/editor-picks.json)
and the listing records (directory/listings.json). Pages carry canonical URLs, breadcrumbs,
and schema.org CollectionPage, ItemList, LocalBusiness, BreadcrumbList and FAQPage data.
"""
from argparse import ArgumentParser
from datetime import date
from html import escape as e
import json
from pathlib import Path

from business_pages import (BASE_URL, ROOT, SITE_NAME, absolute, business_entity, crumbs, json_ld,
                            load_manifest, prefix, social)
from directory_profiles import directions, tel
from directory_records import CATEGORIES, CITY, fill, places, place_label, read_records
from site_navigation import apply_navigation


def initial(name):
    return next((ch.upper() for ch in name if ch.isalnum()), "#")


def plural_title(text):
    return text[:1].upper() + text[1:]


class Site:
    def __init__(self):
        self.data = load_manifest()
        self.guides = {g["slug"]: g for g in json.loads((ROOT / "directory/editor-picks.json").read_text(encoding="utf-8"))["guides"]}
        self.checked = date.fromisoformat(json.loads((ROOT / "directory/editor-picks.json").read_text(encoding="utf-8"))["verified"])
        self.records = {r["slug"]: r for r in read_records()}
        self.groups = {g["key"]: g for g in self.data["groups"]}
        self.cats = self.data["categories"]
        for c in self.cats:
            if c["guide"] not in self.guides:
                raise ValueError(f'{c["path"]}: unknown comparison guide {c["guide"]}')
            for pick in self.guides[c["guide"]]["picks"]:
                for branch, _ in pick[-1]:
                    if branch not in self.records:
                        raise ValueError(f'{c["path"]}: no listing record for {branch}')

    # -- shared fragments -------------------------------------------------
    def in_group(self, key):
        return [c for c in self.cats if c["group"] == key]

    def branches(self, c):
        return [self.records[b] for pick in self.guides[c["guide"]]["picks"] for b, _ in pick[-1]]

    def page(self, path, title, desc, body, graph, trail):
        pre = prefix(path)
        visible = "".join(
            (f'<li><a href="{pre}{e(p)}">{e(n)}</a></li>' if p is not None else f'<li aria-current="page">{e(n)}</li>')
            for n, p in trail)
        trail_data = crumbs(trail)
        trail_data["@id"] = absolute(path) + "#breadcrumb"
        graph = [{"@type": "CollectionPage", "@id": absolute(path), "url": absolute(path), "name": title,
                  "description": desc, "inLanguage": "en-US", "isPartOf": {"@id": BASE_URL + "#website"},
                  "breadcrumb": {"@id": trail_data["@id"]}, **graph.pop(0)}, *graph, trail_data]
        doc = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
               f'<title>{e(title)}</title><meta name="description" content="{e(desc)}">'
               '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">'
               f'{social(title, desc, path)}'
               f'<link rel="stylesheet" href="{pre}assets/editorial.css"><link rel="stylesheet" href="{pre}assets/business.css">'
               f'{json_ld(graph)}</head>'
               '<body class="biz"><a class="skip" href="#main">Skip to content</a><header>Local directory</header><main id="main">'
               f'<nav class="biz-crumbs wrap" aria-label="Breadcrumb"><ol>{visible}</ol></nav>{body}'
               f'</main><footer class="wrap foot">{e(SITE_NAME)} · Local business directory · '
               f'<a href="{pre}directory/">Full directory</a> · <a href="{pre}contribute/">Suggest a correction</a></footer>'
               f'<script src="{pre}assets/business.js" defer></script></body></html>\n')
        return apply_navigation(doc, Path(path) / "index.html")

    def hero(self, kicker, h1, lead, stats, extra=""):
        items = "".join(f"<li>{s}</li>" for s in stats)
        return (f'<section class="biz-hero"><div class="wrap"><p class="kicker">{e(kicker)}</p><h1>{e(h1)}</h1>'
                f'<p class="biz-lead">{e(lead)}</p>{extra}<ul class="biz-stats">{items}</ul></div></section>')

    def search_form(self, pre):
        return (f'<form class="biz-search" role="search" method="get" action="{pre}search/">'
                '<label class="biz-sr" for="biz-q">Search the Huntsville directory</label>'
                '<input id="biz-q" type="search" name="q" placeholder="Try plumber, pizza, museum, bike shop…" autocomplete="off">'
                '<button type="submit">Search</button></form>')

    def category_columns(self, pre, heading="Browse local businesses by category.", eyebrow="Huntsville Businesses"):
        groups = []
        for g in self.data["groups"]:
            cats = self.in_group(g["key"])
            if not cats:
                continue
            links = "".join(f'<a class="biz-cl" href="{pre}{e(c["path"])}" data-name="{e((c["label"] + " " + c["plural"] + " " + g["label"]).lower())}">'
                            f'<span>{e(c["label"])}</span><span aria-hidden="true">→</span></a>' for c in cats)
            groups.append(f'<div class="biz-grp"><div class="biz-ghead"><a href="{pre}{e(g["hub"])}">{e(g["label"])}</a>'
                          f'<span class="biz-cnt">{len(cats)}</span></div><div class="biz-links">{links}</div></div>')
        return (f'<section class="wrap biz-section" id="categories" aria-labelledby="cat-h"><div class="biz-sh"><p class="kicker">{e(eyebrow)}</p>'
                f'<h2 id="cat-h">{e(heading)}</h2><p>{len(self.cats)} categories, from plumbers and HVAC to pizza and museums.</p>'
                '<input class="biz-filter" type="search" placeholder="Filter categories, like “plumber”" aria-label="Filter business categories" hidden></div>'
                '<p class="biz-none" hidden>No matching category. <a href="#categories">Clear the filter</a> or use search.</p>'
                f'<div class="biz-cols">{"".join(groups)}</div></section>')

    def city_links(self, pre):
        links = "".join(f'<a class="dir-chip" href="{pre}{e(c["path"])}">{e(c["city"])} businesses</a>' for c in self.data["cities"])
        return (f'<section class="wrap biz-section" aria-labelledby="city-h"><h2 id="city-h">Explore Huntsville and beyond</h2>'
                f'<div class="biz-chips">{links}<a class="dir-chip" href="{pre}directory/">Full directory &amp; filters</a></div></section>')

    def cta(self, pre):
        return (f'<section class="wrap biz-section"><div class="biz-cta"><div><p class="kicker">For local businesses</p>'
                '<h2>Get your business in front of Huntsville.</h2><p>Listings are free and checked against your official website. '
                'Send a new listing or a correction and an editor will review it before anything is published.</p></div>'
                f'<a class="cta" href="{pre}contribute/">List your business</a></div></section>')

    def category_card(self, c, pre):
        g = self.guides[c["guide"]]
        pick = g["picks"][0]
        return (f'<article class="biz-card"><a class="biz-ph" href="{pre}{e(c["path"])}" tabindex="-1" aria-hidden="true"><b>{e(initial(c["label"]))}</b></a>'
                f'<div class="biz-bd"><span class="biz-bdg">{e(self.groups[c["group"]]["label"])}</span>'
                f'<h3><a href="{pre}{e(c["path"])}">{e(c["h1"])}</a></h3><p class="biz-mt">{len(g["picks"])} {e(c["plural"])} compared</p>'
                f'<p>{e(g.get("browse_note", g["desc"]))}</p><a class="biz-g" href="{pre}{e(c["path"])}">Compare {len(g["picks"])} {e(c["plural"])} →</a></div></article>')

    # -- listing cards ----------------------------------------------------
    def actions(self, r, pre):
        p = r.get("profile", {})
        out = [f'<a class="biz-main" href="{pre}directory/{e(r["slug"])}/">Full listing</a>']
        if p.get("phone"):
            out.append(f'<a href="{tel(p["phone"])}">Call {e(p["phone"])}</a>')
        if p.get("address"):
            out.append(f'<a href="{e(directions(p["address"]))}">Directions</a>')
        out.append(f'<a href="{e(r["source"])}" rel="nofollow">Website</a>')
        return '<div class="biz-act">' + "".join(out) + "</div>"

    def pick_card(self, c, pick, pre, disclosures):
        brand, name, occasion, area, reason, branches = pick
        rows = [self.records[b] for b, _ in branches]
        first = rows[0]
        checked = all(r.get("profile", {}).get("checked") for r in rows)
        meta = e(area) + (' · <span class="biz-ok">✓ Details checked</span>' if checked else ' · <span class="biz-ok">✓ Official site linked</span>')
        notice = f'<p class="biz-disclosure">{e(disclosures[brand])}</p>' if brand in disclosures else ""
        if len(rows) == 1:
            addr = first.get("profile", {}).get("address")
            more = (f'<p class="biz-addr">{e(addr)}</p>' if addr else "") + self.actions(first, pre)
        else:
            items = "".join(f'<li><a href="{pre}directory/{e(b)}/">{e(label)}</a> <small>{e(place_label(self.records[b]))}</small></li>'
                            for b, label in branches)
            more = f'<ul class="biz-branches" aria-label="{e(name)} locations">{items}</ul>'
        return (f'<article class="biz-card{" biz-client" if notice else ""}" id="{e(brand)}" data-business="{e(brand)}">'
                f'<a class="biz-ph" href="{pre}directory/{e(first["slug"])}/" tabindex="-1" aria-hidden="true"><b>{e(initial(name))}</b></a>'
                f'<div class="biz-bd">{notice}<span class="biz-bdg">Best for: {e(occasion)}</span>'
                f'<h3><a href="{pre}directory/{e(first["slug"])}/">{e(name)}</a></h3><p class="biz-mt">{meta}</p><p>{e(reason)}</p>{more}</div></article>')

    # -- page builders ----------------------------------------------------
    def trail_for(self, c):
        g = self.groups[c["group"]]
        trail = [("Home", ""), ("Businesses", "business/")]
        if g["hub"] != "business/":
            trail = [("Home", ""), (g["label"], g["hub"])] if g["hub"] == "food/" else trail + [(g["label"], g["hub"])]
        return trail + [(c["label"], None)]

    def category_page(self, c):
        path, pre = c["path"], prefix(c["path"])
        g = self.guides[c["guide"]]
        group = self.groups[c["group"]]
        disclosures = g.get("disclosures", {})
        rows = self.branches(c)
        cards = "".join(self.pick_card(c, p, pre, disclosures) for p in g["picks"])
        table_rows = []
        for brand, name, occasion, area, reason, branches in g["picks"]:
            recs = [self.records[b] for b, _ in branches]
            phones = ", ".join(r["profile"]["phone"] for r in recs if r.get("profile", {}).get("phone"))
            phone = phones or "On the official site"
            table_rows.append(f'<tr><th scope="row"><a href="{pre}directory/{e(recs[0]["slug"])}/">{e(name)}</a></th>'
                              f'<td>{e(occasion)}</td><td>{e(area)}</td><td>{e(phone)}</td></tr>')
        faqs = [*g["faqs"], *c.get("faq", [])]
        faq_html = "".join(f'<details class="biz-faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faqs)
        siblings = [x for x in self.in_group(c["group"]) if x is not c]
        sib = "".join(f'<a class="dir-chip" href="{pre}{e(x["path"])}">{e(x["label"])}</a>' for x in siblings)
        related = "".join(f'<a class="dir-chip" href="{pre}directory/{e(s)}/">{e(label)}</a>' for s, label in g.get("related", []))
        how = (f'We picked four {e(c["plural"])} that suit different needs and checked each one’s official '
               f'{"menu and location" if c["group"] == "food" else "service and visitor"} details on {self.checked.isoformat()}. '
               'Order follows our editorial comparison, not a rating, and any client relationship is labeled on the card. '
               'Hours, prices and availability change, so confirm them with the business.')
        body = (self.hero(f'Huntsville Business Directory · {group["label"]}', c["h1"], c["lead"],
                          [f'<b>{len(g["picks"])}</b> local {e(c["plural"])} compared', f'<b>{len(rows)}</b> location{"s" if len(rows) != 1 else ""}',
                           f'Details checked <b>{self.checked.strftime("%b %-d, %Y")}</b>'],
                          f'<a class="cta" href="#listings">See the {len(g["picks"])} {e(c["plural"])}</a>')
                + f'<section class="wrap biz-section" id="listings" aria-labelledby="list-h"><div class="biz-sh"><h2 id="list-h">{e(g["intro"])}</h2>'
                f'<p>{e(plural_title(c["plural"]))} serving Huntsville and Madison, Alabama. Open a listing for the address, phone number and directions.</p></div>'
                f'<div class="biz-grid">{cards}</div></section>'
                + f'<section class="wrap biz-section" aria-labelledby="glance-h"><h2 id="glance-h">{e(plural_title(c["plural"]))} in Huntsville at a glance</h2>'
                '<div class="biz-table-wrap"><table class="biz-table"><thead><tr><th scope="col">Business</th><th scope="col">Best for</th>'
                f'<th scope="col">Area</th><th scope="col">Phone</th></tr></thead><tbody>{"".join(table_rows)}</tbody></table></div></section>'
                + f'<section class="wrap biz-section" aria-labelledby="how-h"><h2 id="how-h">How we chose these {e(c["plural"])}</h2><p class="biz-note">{how}</p></section>'
                + (f'<section class="wrap biz-section" aria-labelledby="faq-h"><h2 id="faq-h">Frequently asked questions</h2><div class="biz-faqs">{faq_html}</div></section>' if faqs else "")
                + f'<section class="wrap biz-section" aria-labelledby="more-h"><h2 id="more-h">More {e(group["label"].lower())} in Huntsville</h2>'
                f'<div class="biz-chips">{sib}{related}<a class="dir-chip" href="{pre}{e(group["hub"])}">All {e(group["label"].lower())}</a>'
                f'<a class="dir-chip" href="{pre}directory/{e(c["guide"])}/">Side-by-side comparison</a></div></section>'
                + self.category_columns(pre) + self.city_links(pre) + self.cta(pre))
        items = [{"@type": "ListItem", "position": i, "item": business_entity(r, c["schema"])} for i, r in enumerate(rows, 1)]
        graph = [{"about": {"@type": "Thing", "name": f'{c["label"]} in Huntsville, AL'}, "mainEntity": {"@id": absolute(path) + "#list"}},
                 {"@type": "ItemList", "@id": absolute(path) + "#list", "name": c["h1"], "numberOfItems": len(items), "itemListElement": items}]
        if faqs:
            graph.append({"@type": "FAQPage", "@id": absolute(path) + "#faq", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
        return self.page(path, c["title"], c["desc"], body, graph, self.trail_for(c))

    def item_list(self, path, cats):
        return {"@type": "ItemList", "@id": absolute(path) + "#list", "numberOfItems": len(cats), "itemListElement": [
            {"@type": "ListItem", "position": i, "name": c["h1"], "url": absolute(c["path"])} for i, c in enumerate(cats, 1)]}

    def hub(self):
        path, pre = "business/", "../"
        home = self.in_group("home-services")
        listed = len(self.records)
        body = (self.hero("Huntsville Business Directory", "Huntsville business directory",
                          "Find a local pro for your home, a place to eat or something to do in Huntsville and Madison. Every listing links to the business’s official website.",
                          [f'<b>{listed}</b> local businesses', f'<b>{len(self.cats)}</b> category guides', '<b>2</b> cities: Huntsville &amp; Madison'],
                          self.search_form(pre))
                + '<section class="wrap biz-section" aria-labelledby="home-h"><div class="biz-sh"><p class="kicker">Find a local pro</p>'
                '<h2 id="home-h">Home services in Huntsville</h2><p>Repair and installation companies that serve homes in Huntsville and Madison.</p></div>'
                f'<div class="biz-grid">{"".join(self.category_card(c, pre) for c in home)}</div></section>'
                + '<section class="wrap biz-section" aria-labelledby="pop-h"><div class="biz-sh"><p class="kicker">Popular guides</p>'
                '<h2 id="pop-h">Local businesses Huntsville trusts for everyday plans.</h2><p>Food, shopping and things to do, each compared four ways.</p></div>'
                f'<div class="biz-grid">{"".join(self.category_card(c, pre) for c in self.cats if c["group"] != "home-services")}</div></section>'
                + self.category_columns(pre) + self.city_links(pre) + self.cta(pre))
        graph = [{"about": {"@type": "Thing", "name": "Businesses in Huntsville, AL"}, "mainEntity": {"@id": absolute(path) + "#list"}},
                 self.item_list(path, self.cats)]
        return self.page(path, "Huntsville Business Directory | Local Businesses by Category",
                         f"Browse {listed} local businesses in Huntsville and Madison, AL, by category: plumbers, HVAC, garage doors, restaurants, shops, museums and more.",
                         body, graph, [("Home", ""), ("Businesses", None)])

    def group_hub(self, g):
        path, pre = g["hub"], prefix(g["hub"])
        cats = self.in_group(g["key"])
        seen, rows = set(), []
        for c in cats:
            for r in self.branches(c):
                if r["slug"] not in seen:
                    seen.add(r["slug"])
                    rows.append(r)
        listing = "".join(f'<li><a href="{pre}directory/{e(r["slug"])}/">{e(r["name"])}</a> <small>{e(place_label(r))}</small></li>'
                          for r in sorted(rows, key=lambda r: r["name"].casefold()))
        body = (self.hero(f'Huntsville Business Directory · {g["label"]}', g["h1"], g["lead"],
                          [f'<b>{len(cats)}</b> categories', f'<b>{len(rows)}</b> local listings'])
                + f'<section class="wrap biz-section" aria-labelledby="g-h"><h2 id="g-h">{e(g["label"])} categories</h2>'
                f'<div class="biz-grid">{"".join(self.category_card(c, pre) for c in cats)}</div></section>'
                + f'<section class="wrap biz-section" aria-labelledby="a-h"><h2 id="a-h">All {e(g["label"].lower())} listings (A–Z)</h2><ul class="biz-az">{listing}</ul></section>'
                + self.category_columns(pre) + self.city_links(pre) + self.cta(pre))
        trail = [("Home", ""), (g["label"], None)] if path == "food/" else [("Home", ""), ("Businesses", "business/"), (g["label"], None)]
        graph = [{"about": {"@type": "Thing", "name": f'{g["label"]} in Huntsville, AL'}, "mainEntity": {"@id": absolute(path) + "#list"}},
                 self.item_list(path, cats)]
        return self.page(path, g["title"], g["desc"], body, graph, trail)

    def city_hub(self, city):
        path, pre, name = city["path"], prefix(city["path"]), city["city"]
        rows = [r for r in self.records.values() if name in places(r)]
        blocks = []
        for cat in CATEGORIES:
            members = sorted((r for r in rows if r["category"] == cat), key=lambda r: r["name"].casefold())
            if not members:
                continue
            items = "".join(f'<li><a href="{pre}directory/{e(r["slug"])}/">{e(r["name"])}</a>'
                            f'{"" if r["visit_city"] == name else " <small>(serves " + e(name) + ")</small>"}</li>' for r in members)
            blocks.append(f'<div class="biz-grp"><div class="biz-ghead"><a href="{pre}directory/{e(CATEGORIES[cat])}/">{e(cat)}</a>'
                          f'<span class="biz-cnt">{len(members)}</span></div><ul class="biz-az">{items}</ul></div>')
        local_cats = [c for c in self.cats if any(name in places(r) for r in self.branches(c))]
        chips = "".join(f'<a class="dir-chip" href="{pre}{e(c["path"])}">{e(c["label"])}</a>' for c in local_cats)
        body = (self.hero(f"Huntsville Business Directory · {name}, AL", city["h1"],
                          f"Every business we list in {name}, Alabama, grouped by category. Service-area pros that cover {name} are marked.",
                          [f'<b>{len(rows)}</b> businesses in or serving {e(name)}', f'<b>{len(local_cats)}</b> category guides'])
                + f'<section class="wrap biz-section" aria-labelledby="c-h"><h2 id="c-h">Popular categories in {e(name)}</h2><div class="biz-chips">{chips}</div></section>'
                + f'<section class="wrap biz-section" aria-labelledby="l-h"><h2 id="l-h">{e(name)} businesses by category</h2><div class="biz-cols">{"".join(blocks)}</div></section>'
                + self.city_links(pre) + self.cta(pre))
        graph = [{"about": {"@type": "City", "name": f"{name}, AL"}, "mainEntity": {"@id": absolute(path) + "#list"}},
                 {"@type": "ItemList", "@id": absolute(path) + "#list", "numberOfItems": len(rows), "itemListElement": [
                     {"@type": "ListItem", "position": i, "name": r["name"], "url": absolute(f'directory/{r["slug"]}/')}
                     for i, r in enumerate(sorted(rows, key=lambda r: r["name"].casefold()), 1)]}]
        return self.page(path, city["title"], city["desc"], body, graph, [("Home", ""), ("Businesses", "business/"), (f"{name}, AL", None)])

    # -- links from existing pages ---------------------------------------
    def entry_links(self, pre):
        chips = "".join(f'<a class="dir-chip" href="{pre}{e(c["path"])}">{e(c["label"])}</a>' for c in self.cats)
        return (f'<section class="wrap dir-continue" aria-labelledby="biz-entry-h"><h2 id="biz-entry-h">Browse local businesses by category</h2>'
                f'<div class="dir-actions"><a class="dir-chip" href="{pre}business/">All business categories</a>{chips}</div></section>')

    def home_schema(self):
        graph = [{"@type": "WebSite", "@id": BASE_URL + "#website", "url": BASE_URL, "name": SITE_NAME, "inLanguage": "en-US",
                  "publisher": {"@id": BASE_URL + "#organization"},
                  "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": BASE_URL + "search/?q={search_term_string}"},
                                      "query-input": "required name=search_term_string"}},
                 {"@type": "Organization", "@id": BASE_URL + "#organization", "name": SITE_NAME, "url": BASE_URL,
                  "logo": {"@type": "ImageObject", "url": BASE_URL + "assets/logo.png", "width": 1780, "height": 679}}]
        return f'<link rel="canonical" href="{e(BASE_URL)}">' + json_ld(graph)

    def outputs(self):
        out = {ROOT / "business/index.html": self.hub()}
        for g in self.data["groups"]:
            if g["hub"] != "business/":
                out[ROOT / g["hub"] / "index.html"] = self.group_hub(g)
        for city in self.data["cities"]:
            out[ROOT / city["path"] / "index.html"] = self.city_hub(city)
        for c in self.cats:
            out[ROOT / c["path"] / "index.html"] = self.category_page(c)
        home = ROOT / "index.html"
        page = fill(home.read_text(encoding="utf-8"), "home-business", self.entry_links("./"))
        out[home] = fill(page, "home-schema", self.home_schema())
        main = ROOT / "directory/index.html"
        out[main] = fill(main.read_text(encoding="utf-8"), "business-hub", self.entry_links("../"))
        return out


def main():
    parser = ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = Site().outputs()
    for path, content in outputs.items():
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Outdated business page: {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    print(f"{len(outputs)} business directory pages and entry points synchronized")


if __name__ == "__main__":
    main()
