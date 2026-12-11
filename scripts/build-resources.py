#!/usr/bin/env python3
"""Render the verified official resource register as portable static pages."""
import argparse
from datetime import date
import html
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from site_navigation import apply_navigation

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "resources/sources.json"
def esc(value):
    return html.escape(value, quote=True)
def checked_url(url):
    u=urlsplit(url)
    if u.scheme!="https" or not u.hostname or u.username or u.password:
        raise ValueError(f"Expected a public HTTPS source: {url}")
    return esc(url)
def wrap(title, lead, parent, body):
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="description" content="{esc(lead)}"><title>{esc(title)} | All About Huntsville &amp; Madison County</title>'
        f'<link rel="stylesheet" href="{parent}assets/editorial.css"></head><body>'
        '<a class="skip" href="#main">Skip to content</a>'
        f'<header><div class="wrap mast"><a href="{parent}"><img src="{parent}assets/logo.png" width="1780" height="679" alt="All About Huntsville &amp; Madison County home"></a>'
        '<nav aria-label="Main navigation"><ul>'
        f'<li><a href="{parent}directory/">Directory</a></li><li><a href="{parent}events/">Events</a></li>'
        f'<li><a href="{parent}guides/">Guides</a></li><li><a href="{parent}resources/">Resources</a></li></ul></nav></div></header>'
        f'<main id="main"><section class="section band"><div class="wrap"><p class="kicker">Huntsville &amp; Madison County · Official links</p><h1>{esc(title)}</h1><p>{esc(lead)}</p></div></section>'
        f'<section class="wrap section">{body}</section></main><footer class="wrap foot">All About Huntsville &amp; Madison County · Independent local guide</footer></body></html>\n'
    )
def generate(data):
    checked=date.fromisoformat(data["verified"]).strftime("%B %d, %Y")
    ids=set(); out={}; tiles=[]
    for section in data["sections"]:
        key=section["id"]
        if not re.fullmatch("[a-z-]+",key) or key in ids:
            raise ValueError(f"Invalid or duplicate resource section: {key}")
        ids.add(key)
        title, lead=section["title"],section["lead"]
        tiles.append(f'<article class="card"><h3><a href="./{key}/">{esc(title)}</a></h3><p>{esc(lead)}</p></article>')
        cards=[]
        for name,provider,desc,url in section["links"]:
            cards.append(f'<article class="card"><p class="meta">{esc(provider)}</p><h3><a href="{checked_url(url)}">{esc(name)}</a></h3><p>{esc(desc)}</p></article>')
        content=(f'<p><a href="../">All local resources</a></p><h2>Go to an official source</h2><div class="grid two">{"".join(cards)}</div>'
                 f'<p class="note">{esc(section["note"])}</p><p><small>Source links last checked {checked}. Visit the source for current information.</small></p>')
        out[ROOT/"resources"/key/"index.html"]=wrap(title,lead,"../../",content)
    out[ROOT/"resources/index.html"]=wrap("Local resources","Start with official sources for weather, visiting, public services, work, and housing.","../",
        '<h2>Go directly to the source</h2><div class="grid two">'+"".join(tiles)+f'</div><p><small>Source links last checked {checked}. No live feed or application portal is provided here.</small></p>')
    return {p:apply_navigation(body,p.relative_to(ROOT)) for p,body in out.items()}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--check",action="store_true");a=ap.parse_args()
    data=json.loads(DATA.read_text(encoding="utf-8")); results=generate(data)
    for path,body in results.items():
        if a.check:
            if not path.is_file() or path.read_text(encoding="utf-8")!=body:
                raise SystemExit(f"Resource page is out of date: {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body,encoding="utf-8")
    print(f'{len(results)} resource pages; {sum(len(s["links"]) for s in data["sections"])} official links')
