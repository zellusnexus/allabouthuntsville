#!/usr/bin/env python3
"""Check that the four-business guides remain discoverable after updates."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
directory = ROOT / "directory"
manifest = json.loads((directory / "editor-picks.json").read_text(encoding="utf-8"))
records = json.loads((ROOT / "search/index-data.json").read_text(encoding="utf-8"))
indexed = {(row["kind"], row["path"]) for row in records}

for guide in manifest["guides"]:
    slug = guide["slug"]
    parent = guide.get("parent", ["food-drink"])[0]
    html = (directory / slug / "index.html").read_text(encoding="utf-8")
    names = re.findall(r'data-business="([^"]+)"', html)
    assert len(set(names)) == len(names) == 4, slug
    assert names == [pick[0] for pick in guide["picks"]], slug
    assert ("Guide", f"directory/{slug}/") in indexed, slug
    assert f'href="../{slug}/"' in (directory / parent / "index.html").read_text(encoding="utf-8"), slug
    for pick in guide["picks"]:
        for branch, label in pick[-1]:
            assert ("Listing", f"directory/{branch}/") in indexed, (slug, branch)
            assert f'href="../{branch}/"' in html, (slug, branch)

print(f'{len(manifest["guides"])} directory guides and linked profiles checked for navigation and search')
