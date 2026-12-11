#!/usr/bin/env python3
"""Check menu links, active states, responsive styling and generator idempotence."""
from pathlib import Path
import re
from site_navigation import ROOT, DESTINATIONS, apply_navigation
pages=list(ROOT.rglob("index.html"))
for p in pages:
    rel=p.relative_to(ROOT)
    if any(s.startswith(".") for s in rel.parts):
        continue
    page=p.read_text(encoding="utf-8")
    head=re.search(r'<header class="site-header">(.+?)</header>',page,re.S)[1]
    assert apply_navigation(page,rel)==page, rel
    assert head.count('aria-label="Main menu"')==2, rel
    assert head.count('aria-current=')==2, rel
    assert '<summary>' in head and '>Menu</summary>' in head, rel
    prefix="../"*(len(rel.parts)-1) or "./"
    assert f'href="{prefix}assets/site-nav.css"' in page, rel
    for slug,label in DESTINATIONS:
        href=prefix+(slug+"/" if slug else "")
        assert len(re.findall(r'<li><a href="'+re.escape(href)+r'"[^>]*>'+label+r'</a></li>',head))==2,(rel,label)
css=(ROOT/"assets/site-nav.css").read_text()
assert "@media(max-width:58rem)" in css
assert ".site-desktop-nav{display:none}" in css
assert ".site-mobile-menu:not([open]) nav{display:none}" in css
print(f"{len(pages)} menu consistency, current-page and relative-link checks passed")
