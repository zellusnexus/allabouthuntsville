#!/usr/bin/env python3
"""Exercise changed coverage, presentation, counts and search without publishing."""
from pathlib import Path
import copy
import json
import re
import runpy
from directory_records import read_records, render_city, render_comparisons, render_main, validate

ROOT = Path(__file__).resolve().parents[1]
directory = ROOT / "directory"
rows = read_records()
candidate = copy.deepcopy(rows)
edit = next(r for r in candidate if r["slug"] == "garrison-and-garrison")
edit.update(name="Synthetic Directory Test & Co", service_cities=["Madison"], summary="Synthetic-only test service")
candidate = validate(candidate)

def html(path):
    return (directory / path).read_text(encoding="utf-8")

main = render_main(html("index.html"), candidate)
madison = render_city(html("madison/index.html"), "Madison", candidate)
huntsville = render_city(html("huntsville/index.html"), "Huntsville", candidate)
assert 'id="garrison-and-garrison" data-cities="Madison"' in main
assert 'Synthetic Directory Test &amp; Co' in main
assert '<a href="../garrison-and-garrison/">Synthetic Directory Test &amp; Co</a> <small>(serves this city)</small>' in madison
assert 'href="../garrison-and-garrison/"' not in huntsville

def count(page, city):
    return int(re.search(rf'<option value="{city}">{city} \(([0-9]+)\)</option>', page)[1])

assert count(main, "Huntsville") == count(html("index.html"), "Huntsville") - 1
assert count(main, "Madison") == count(html("index.html"), "Madison")
assert f'{len(rows)} listings</p>' in main
index = runpy.run_path(str(ROOT / "scripts/build-index.py"))
search = index["build_index"](index["pages"](), listings=candidate)
hit = next(x for x in search if x["path"] == "directory/garrison-and-garrison/")
assert (hit["title"],hit["summary"],hit["city"],hit["serviceCities"]) == (
    "Synthetic Directory Test & Co", "Synthetic-only test service", "", ["Madison"]
)
assert not any("Synthetic Directory Test" in html(p) for p in ("index.html", "madison/index.html", "huntsville/index.html"))
for bad_rows in (candidate + [edit], [dict(edit, source="http://example.com")], [dict(edit, slug="no-such-profile")], [dict(edit, service_cities=[])]):
    try:
        validate(bad_rows)
    except ValueError:
        pass
    else:
        raise AssertionError(f"Invalid listing accepted: {bad_rows[-1]}")
print("Synthetic service-area change propagated through cards, both city hubs, counts and search; fixture not published")

guides = json.loads((directory / "editor-picks.json").read_text(encoding="utf-8"))["guides"]
main_template = html("index.html")
pattern = r'<section class="comparison-section"[\s\S]*?</section>'
section = re.search(pattern, render_comparisons(main_template, guides))[0]
assert len(re.findall(r'<li><a href="./', section)) == len(guides)
assert section.index("Eat &amp; drink") < section.index("Go out") < section.index("Find local help")
assert section.index("Barbecue") < section.index("Coffee &amp; brunch")
assert section.index("Bike shops") < section.index("Indoor family outings") < section.index("Parks, walks")
assert render_comparisons(main_template, list(reversed(guides))) == render_comparisons(main_template, guides)
empty = render_comparisons(main_template, [])
assert 'id="comparison-guides"' not in empty and 'href="#comparison-guides"' not in empty
sample = {"slug":"synthetic-only","h1":"X < Y","desc":"A & B","parent":["unassigned"]}
rendered = render_comparisons(main_template, [sample])
assert 'More local guides' in rendered and 'X &lt; Y' in rendered and 'A &amp; B' in rendered
try:
    render_comparisons(main_template, [sample, sample])
except ValueError:
    pass
else:
    raise AssertionError("Duplicate browse guide was accepted")
print("Directory comparison index checks passed: coverage, order, escaping, fallback and empty state")
