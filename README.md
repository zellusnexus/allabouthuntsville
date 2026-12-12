# allabouthuntsville
## Contributions

The [editorial workflow](EDITORIAL.md) covers publication checks and the setup required before online intake opens. Contribution tools currently create a device-only draft and do not submit anything.

## Search and sitemap maintenance

GitHub Pages still serves the checked-in HTML directly. After changing listings, guides, or events, run `python3 scripts/build-index.py` to regenerate the search index and sitemap. Run `python3 scripts/build-index.py --check` and `node scripts/test-search.cjs` to validate. No packages or build step are required on the host. The sitemap, event calendar URLs and nested 404 links share the base in `site.json`. After the final host is approved, change this value and run `python3 scripts/build-events.py`, `python3 scripts/build-not-found.py`, and `python3 scripts/build-index.py`, then preflight and the public `python3 scripts/check-preview.py` smoke check. Individual event details remain reachable through the calendar but are omitted from the evergreen sitemap.

See the [launch checklist](LAUNCH.md) for what is live versus still planned.

## Updating event dates

Edit the approved events in `events/events.json`. Keep each session ID and calendar UID stable when moving its time; increment its sequence. Mark confirmed cancellations instead of silently deleting the session and keep the official source. Use the time-zone offset that applies on the actual date. Then run `python3 scripts/build-events.py` followed by `python3 scripts/build-index.py`; both support `--check`. Run `python3 scripts/test-event-pipeline.py` to verify a synthetic schedule change and cancellation without publishing either. The checked-in pages still work without a server or hosted build step.

**Directory listings:** Edit `directory/listings.json`; each slug owns a stable `directory/<slug>/` URL. Existing handwritten profiles keep their editorial text. New listings can use a `profile` object for the checked date, visit or service tip, phone, optional official details link, chosen category art, and a physical address only when readers can visit. Use `visit_city: null` for service-area providers and assign verified `service_cities`. The same listing may appear under both city filters but counts only once overall. Add four distinct options per comparison in `directory/editor-picks.json`. Run `python3 scripts/build-category-picks.py`, `python3 scripts/build-directory.py`, `python3 scripts/build-business.py`, then `python3 scripts/build-index.py` and preflight. Keyword category pages under `business/` and `food/` are defined in `business/categories.json` (see [Directory strategy](DIRECTORY-STRATEGY.md)). This updates profiles, category and city pages, the listing grid, specialty links, comparison guides, search, and sitemap without a hosting build step. Only use rights-cleared business photos with credits; illustrations are labeled and are not photos of the listing.

Official resource links live in `resources/sources.json`. Verify source links before updating the checked date; run `python3 scripts/build-resources.py` followed by `python3 scripts/build-index.py` after edits, then run both with `--check`. These pages are link-outs, not live feeds.

The site-wide menu is maintained in `scripts/site_navigation.py` and `assets/site-nav.css`. After adding a public page, run `python3 scripts/site_navigation.py` to apply it, and `python3 scripts/site_navigation.py --check` to verify consistency. On small screens, the native Menu control works without JavaScript.

Run `python3 scripts/preflight.py` for all offline release checks. The [operator handoff](OPERATOR-HANDOFF.md) explains the review queue and provider-dependent launch decisions.
