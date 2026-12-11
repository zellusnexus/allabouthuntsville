#!/usr/bin/env python3
"""Generate the buildless search payload and sitemap, and check site links."""
import argparse
import json
import re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "/allabouthuntsville/"
DEFAULT_BASE = "https://zellusnexus.github.io" + PREFIX

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.ids, self.links, self.title, self.description = path, set(), [], "", ""
        self.in_title = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            if a["id"] in self.ids:
                raise ValueError(f"{self.path}: repeated id {a['id']}")
            self.ids.add(a["id"])
        self.links.extend(a[k] for k in ("href", "src", "action") if a.get(k))
        if tag == "meta" and a.get("name") == "description":
            self.description = a.get("content", "")
        if tag == "title":
            self.in_title = True
    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
    def handle_data(self, text):
        if self.in_title:
            self.title += text

def clean(text):
    return " ".join(unescape(re.sub("<[^>]+>", "", text)).split())

def pages():
    out = {}
    for path in sorted(ROOT.rglob("*.html")):
        name = path.relative_to(ROOT).as_posix()
        if name.startswith("."):
            continue
        item = Page(name)
        item.feed(path.read_text(encoding="utf-8"))
        out[name] = item
    return out

def path_url(path):
    return path.removesuffix("index.html")

def check_links(all_pages):
    count = 0
    for name, page in all_pages.items():
        for href in page.links:
            u = urlsplit(urljoin("https://check.invalid" + PREFIX + name, href))
            if u.hostname != "check.invalid":
                continue
            if not u.path.startswith(PREFIX):
                raise ValueError(f"{name}: path leaves Pages project: {href}")
            target = unquote(u.path[len(PREFIX):])
            if not target or target.endswith("/"):
                target += "index.html"
            if not (ROOT / target).is_file():
                raise ValueError(f"{name}: missing {href} ({target})")
            if u.fragment and target in all_pages and unquote(u.fragment) not in all_pages[target].ids:
                raise ValueError(f"{name}: missing fragment {href}")
            count += 1
    return count

def build_index(all_pages, manifest=None):
    raw = (ROOT / "directory/index.html").read_text(encoding="utf-8")
    cards = re.findall(r'<li class="entry" id="([^"]+)" data-city="([^"]+)" data-category="([^"]+)">([\s\S]*?)</li>', raw)
    if not cards:
        raise ValueError("Directory index did not yield listing records")
    docs = []
    seen = set()
    def add(x):
        if x["path"] in seen:
            raise ValueError(f"Duplicate indexed URL: {x['path']}")
        seen.add(x["path"])
        docs.append(x)
    for slug, city, category, card in cards:
        heading = re.search(r"<h2>([\s\S]*?)</h2>", card)
        desc = re.findall(r"<p(?:\s[^>]*)?>([\s\S]*?)</p>", card)
        target = f"directory/{slug}/index.html"
        add({"path": path_url(target) if target in all_pages else f"directory/#{slug}",
             "title": clean(heading[1]), "summary": clean(desc[-1]),
             "kind": "Listing", "city": city, "keywords": unescape(category)})
    if manifest is None:
        manifest = json.loads((ROOT / "events/events.json").read_text(encoding="utf-8"))
    for event in manifest["events"]:
        target = f"events/{event['id']}/index.html"
        if target not in all_pages:
            raise ValueError(f"Event detail page missing: {target}")
        add({"path": path_url(target), "title": event["name"], "summary": event["summary"],
             "kind": "Event", "city": event["city"], "keywords": event["kind"]+" "+event["venue"][0],
             "ends": [s["end"] for s in event["times"] if event.get("status")!="cancelled" and s.get("status")!="cancelled"]})
    for name,page in all_pages.items():
        if name in ("index.html","search/index.html","404.html") or path_url(name) in seen:
            continue
        if not page.title.strip() or not page.description.strip():
            raise ValueError(f"Missing metadata: {name}")
        title = page.title.split(" | ")[0].strip()
        city = "Huntsville" if name in ("directory/huntsville/index.html", "guides/huntsville-afternoon/index.html") else "Madison" if name in ("directory/madison/index.html", "guides/madison-afternoon/index.html") else ""
        add({"path": path_url(name), "title": title, "summary": page.description,
             "kind": "Guide", "city": city, "keywords": "Huntsville Madison directory calendar"})
    return sorted(docs,key=lambda x:(x["kind"], x["title"].casefold()))

def build_sitemap(all_pages, base):
    prefix = base.rstrip("/") + "/"
    urls = [prefix + path_url(x) for x in sorted(all_pages)
            if x not in ("search/index.html", "404.html") and (not x.startswith("events/") or x in ("events/index.html","events/today/index.html","events/weekend/index.html","events/free/index.html","events/orion/index.html","events/big-spring-park/index.html","events/burritt-on-the-mountain/index.html"))]
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{escape(u)}</loc></url>\n" for u in urls) + "</urlset>\n"

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--base",default=DEFAULT_BASE)
    args=parser.parse_args()
    pp=pages()
    checks=check_links(pp)
    records=build_index(pp)
    outputs={
        ROOT/"search/index-data.json":json.dumps(records,ensure_ascii=False,indent=2)+"\n",
        ROOT/"sitemap.xml":build_sitemap(pp,args.base),
    }
    for target,text in outputs.items():
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8")!=text:
                raise SystemExit(f"Outdated generated file: {target.relative_to(ROOT)}")
        else:
            target.write_text(text,encoding="utf-8")
    print(f"{len(pp)} HTML pages, {checks} internal targets, {len(records)} searchable records")
if __name__=="__main__":
    main()
