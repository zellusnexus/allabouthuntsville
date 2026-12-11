#!/usr/bin/env python3
"""Regenerate listing cards and city memberships; retain editorial surroundings."""
from argparse import ArgumentParser
import json
from directory_records import CITY, ROOT, fill, read_records, render_city, render_comparisons, render_main


def main():
    parser = ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = read_records()
    directory = ROOT / "directory"
    main_page = directory / "index.html"
    guides = json.loads((directory / "editor-picks.json").read_text(encoding="utf-8"))["guides"]
    main = render_comparisons(render_main(main_page.read_text(encoding="utf-8"), rows), guides)
    home = ROOT / "index.html"
    jump = '<a class="cta secondary" href="./directory/#comparison-guides">Compare local picks</a>' if guides else ""
    outputs = [(main_page, main), (home, fill(home.read_text(encoding="utf-8"), "home-comparison-jump", jump))]
    for city in CITY:
        page = directory / city.lower() / "index.html"
        outputs.append((page, render_city(page.read_text(encoding="utf-8"), city, rows)))
    for path, content in outputs:
        if args.check:
            if path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Outdated generated directory block: {path.relative_to(ROOT)}")
        else:
            path.write_text(content, encoding="utf-8")
    print(f"{len(rows)} directory profiles synchronized across the main directory and both cities; {len(guides)} comparisons linked")


if __name__ == "__main__":
    main()
