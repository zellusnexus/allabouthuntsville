# allabouthuntsville
## Contributions

The [editorial workflow](EDITORIAL.md) covers publication checks and the setup required before online intake opens. Contribution tools currently create a device-only draft and do not submit anything.

## Search and sitemap maintenance

GitHub Pages still serves the checked-in HTML directly. After changing listings, guides, or events, run `python3 scripts/build-index.py` to regenerate the search index and sitemap. Run `python3 scripts/build-index.py --check` and `node scripts/test-search.cjs` to validate. No packages or build step are required on the host. The sitemap, event calendar URLs and nested 404 links share the base in `site.json`. After the final host is approved, change this value and run `python3 scripts/build-events.py`, `python3 scripts/build-not-found.py`, and `python3 scripts/build-index.py`, then preflight and the public `python3 scripts/check-preview.py` smoke check. Individual event details remain reachable through the calendar but are omitted from the evergreen sitemap.

See the [launch checklist](LAUNCH.md) for what is live versus still planned.

## Updating event dates

Edit the approved events in `events/events.json`. Keep each session ID and calendar UID stable when moving its time; increment its sequence. Mark confirmed cancellations instead of silently deleting the session and keep the official source. Use the time-zone offset that applies on the actual date. Then run `python3 scripts/build-events.py` followed by `python3 scripts/build-index.py`; both support `--check`. Run `python3 scripts/test-event-pipeline.py` to verify a synthetic schedule change and cancellation without publishing either. The checked-in pages still work without a server or hosted build step.

**Directory listings:** Edit `directory/listings.json` and keep the profile at `directory/<slug>/index.html`. Use `visit_city` for a location readers can visit (or `null` for a mobile provider), and list only verified `service_cities`. The same profile can appear under two city filters, but is counted once in the overall directory. Keep the official source and its link label with the entry. Run `python3 scripts/build-directory.py` and then `python3 scripts/build-index.py`. The main directory cards and both city-page lists are generated; edit surrounding guides or profile prose separately. Four-business editorial selections remain in `directory/editor-picks.json`; the directory comparison index uses each guide’s parent category, with optional `browse_label` and `browse_note`. Run preflight before publishing.

Official resource links live in `resources/sources.json`. Verify source links before updating the checked date; run `python3 scripts/build-resources.py` followed by `python3 scripts/build-index.py` after edits, then run both with `--check`. These pages are link-outs, not live feeds.

The site-wide menu is maintained in `scripts/site_navigation.py` and `assets/site-nav.css`. After adding a public page, run `python3 scripts/site_navigation.py` to apply it, and `python3 scripts/site_navigation.py --check` to verify consistency. On small screens, the native Menu control works without JavaScript.

Run `python3 scripts/preflight.py` for all offline release checks. The [operator handoff](OPERATOR-HANDOFF.md) explains the review queue and provider-dependent launch decisions.
