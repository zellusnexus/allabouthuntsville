#!/usr/bin/env python3
"""Keep nested 404 links absolute without hard-coding the preview host."""
from argparse import ArgumentParser
from html import escape
from site_config import BASE_URL, ROOT

parser = ArgumentParser()
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
template = (ROOT / "scripts/templates/not-found.tmpl").read_text(encoding="utf-8")
rendered = template.replace("{{SITE_BASE}}", escape(BASE_URL, quote=True))
page = ROOT / "404.html"
if args.check:
    if page.read_text(encoding="utf-8") != rendered:
        raise SystemExit("Outdated 404 links; run scripts/build-not-found.py.")
else:
    page.write_text(rendered, encoding="utf-8")
print("404 fallback links match the configured site URL")
