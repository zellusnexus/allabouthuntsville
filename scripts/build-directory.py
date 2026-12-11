#!/usr/bin/env python3
"""Regenerate listing cards and city memberships; retain editorial surroundings."""
from argparse import ArgumentParser
from directory_records import CITY, ROOT, read_records, render_city, render_main


def main():
    parser = ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = read_records()
    directory = ROOT / "directory"
    main_page = directory / "index.html"
    outputs = [(main_page, render_main(main_page.read_text(encoding="utf-8"), rows))]
    for city in CITY:
        page = directory / city.lower() / "index.html"
        outputs.append((page, render_city(page.read_text(encoding="utf-8"), city, rows)))
    for path, content in outputs:
        if args.check:
            if path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Outdated generated directory block: {path.relative_to(ROOT)}")
        else:
            path.write_text(content, encoding="utf-8")
    print(f"{len(rows)} directory profiles synchronized across the main directory and both cities")


if __name__ == "__main__":
    main()
