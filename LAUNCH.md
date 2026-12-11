# Static preview and launch status

The working site is [on GitHub Pages](https://zellusnexus.github.io/allabouthuntsville/). It is **not** the finished implementation of every item in the reference-site blueprint, and the production domain is not connected. Static HTML/CSS/JS is the implementation constraint; external workflows, if approved, remain separate from the public site.

| Blueprint area | Live in the preview | Next work or decision |
| --- | --- | --- |
| Foundation and discovery | Branded homepage, category/city navigation, keyboard skip link, sitewide search, XML sitemap, and custom 404. | Verify production host and DNS control; check canonical URLs after the domain is connected. Run wider device and accessibility checks before launch. |
| Events and venues | Curated calendar, ten event detail pages/twelve sessions, actual-date downloads, date/city/type/admission filters, directions, past-date view, and links to several venue profiles. | Three venue guides and a repeatable event generator are in place; target inventory remains 30–50 verified occurrences from 8–12 approved sources. Source refresh, cancellation review and newsletter reuse aren’t running. |
| Places and directory | Six top-level topic guides, a bike-shop specialty, two city directories, 25 original, independently verified listings and individual profiles. Several pages have credited licensed photos. | Expand source-verified food, recreation and service coverage toward the blueprint’s 60–100 place target. Add maps or additional attributes only if reliable and useful. No rating scrape, paid priority or verified ownership workflow. |
| Editorial and newsletter | Two illustrated city itineraries, current event highlights, and original editorial category guides. | Build useful local resource pages and news briefs. Newsletter archive, opt-in, campaigns and cadence need a provider, editor and send approval. |
| Contributions and operations | Guidance and device-only draft files for listing additions, corrections and events. Publishing checklist and local QA scripts. | Approve private intake, recipient, retention and privacy terms. Add source rechecks, dedup/review, link health, expiry and issue assembly as separate editorial jobs. No live delivery or publishing automation is inferred from this preview. |
| Advertiser products | No sponsor inventory, quote matching, payment or accounts are presented as live. | Approve one clearly labeled sponsor pilot and fulfillment rules before a portal, lead sharing, recurring billing or paid placements. |
| Weather, housing, jobs and additional coverage | Official first-party resource guides for weather, visitor/lodging planning, city services, jobs, and housing. No live feeds, listings or rankings are implied. | Official resource/forecast link-outs can ship without a feed. Automated weather and jobs/homes inventory need approved sources and maintenance. |

## Release checks

- Browser smoke check: first Tab focuses the skip link; searching “bike shop” returns the category guide and listings; free-admission filter keeps Lowe Mill’s separate $10 parking notice; synthetic contribution draft downloads locally and displays “Nothing was submitted.”
- Repeatable checks: `python3 scripts/build-index.py --check`, plus `node scripts/test-search.cjs`, `node scripts/test-draft.cjs`, `node scripts/test-home.cjs`, and `node scripts/test-calendar.cjs`.
- Photo license and credit are displayed beside each reused photo. Approved copies can be stored in Uploadcare; the preview uses verified Wikimedia delivery links where the Uploadcare delivery domain is not confirmed.
- When the production domain is active, regenerate the sitemap with its base URL and update the absolute fallback links in `404.html`. Do not replace DNS settings blindly or disturb mail records. Re-run verification on the production host before announcing a launch.
