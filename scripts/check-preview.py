#!/usr/bin/env python3
"""Check public launch routes and their current content, without changing state."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree
import json
import re
from site_config import BASE_URL, ROOT, checked_base


def fetch(base, path, expected):
    request = Request(base + path, headers={"User-Agent": "AllAboutHuntsville release check"})
    try:
        response = urlopen(request, timeout=20)
    except HTTPError as error:
        response = error
    except (TimeoutError, URLError) as error:
        raise ValueError(f"{path or 'homepage'}: public route request failed: {error}") from error
    with response:
        if response.code != expected:
            raise ValueError(f"{path or 'homepage'}: expected {expected}, got {response.code}")
        if not response.geturl().startswith(base):
            raise ValueError(f"{path}: redirected outside configured site")
        return response.read().decode("utf-8")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=checked_base, default=BASE_URL)
    base = parser.parse_args().base
    directory = ROOT / "directory"
    guides = json.loads((directory / "editor-picks.json").read_text(encoding="utf-8"))["guides"]
    listings = json.loads((directory / "listings.json").read_text(encoding="utf-8"))
    expected_listings = {f'directory/{x["slug"]}/' for x in listings}
    events = json.loads((ROOT / "events/events.json").read_text(encoding="utf-8"))["events"]
    calendar = f'events/{events[0]["id"]}/{events[0]["times"][0]["id"]}.ics'
    checks = {
        "": "Compare local picks",
        "directory/": f"{len(listings)} listings</p>",
        "directory/huntsville/": "serves this city",
        "directory/madison/": "serves this city",
        "events/": 'id="event-filters"',
        "events/free/": "Free admission",
        "search/": "Search",
        "resources/": "Resources",
        "contribute/": "form-action 'none'",
        calendar: "BEGIN:VCALENDAR",
        "not-a-real-page-release-check/nested/": "We couldn’t find that page.",
    }
    checks["directory/home-services/"] = "Explore this category"
    checks["directory/blue-apple-books/"] = "14 Main Street"
    checks["directory/scott-plumbing/"] = 'href="tel:+12567016181"'
    checks["directory/huntsville-museum-of-art/"] = "CC BY-SA 4.0"
    checks.update({f'directory/{g["slug"]}/': 'class="grid two"' for g in guides})
    with ThreadPoolExecutor(max_workers=3) as workers:
        pending = {path: workers.submit(fetch, base, path, 404 if path.startswith("not-a-real-") else 200)
                   for path in (*checks, "sitemap.xml", "search/index-data.json")}
        bodies = {path: job.result() for path, job in pending.items()}
    for path, marker in checks.items():
        if marker not in bodies[path]:
            raise ValueError(f"{path or 'homepage'} is missing its release marker: {marker}")
    for g in guides:
        page = bodies[f'directory/{g["slug"]}/']
        if re.findall(r'data-business="([^"]+)"', page) != [pick[0] for pick in g["picks"]]:
            raise ValueError(f'{g["slug"]}: published guide does not match manifest')
    sitemap = ElementTree.fromstring(bodies["sitemap.xml"])
    locations = {str(node.text) for node in sitemap.findall(".//{*}loc")}
    if {base + path for path in expected_listings} - locations or any(not url.startswith(base) for url in locations):
        raise ValueError("Sitemap has missing listing URLs or a stale site host")
    published = json.loads(bodies["search/index-data.json"])
    if {x["path"] for x in published if x["kind"] == "Listing"} != expected_listings:
        raise ValueError("Public search data does not match the directory manifest")
    if base not in bodies["not-a-real-page-release-check/nested/"] or base not in bodies[calendar]:
        raise ValueError("Fallback or calendar references old base URL")
    print(f"{len(bodies)} public routes checked, including HTTP 404; {len(listings)} listing paths and {len(guides)} comparisons match the release")


if __name__ == "__main__":
    main()
