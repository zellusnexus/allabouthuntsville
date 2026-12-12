# Static preview and launch status

The working site is [on GitHub Pages](https://zellusnexus.github.io/allabouthuntsville/). The static preview is public and functional; **allabouthuntsvillemadison.com is not serving it**. On December 11, 2026 the custom domain responded with a redirect script to its own `/lander`, not the site. No DNS or mail changes were made.

## Live now

| Area | What works on the preview | What remains |
| --- | --- | --- |
| Directory | 53 profiles, 12 four-option comparison guides, 6 top-level categories, 2 city indexes, and a listing grid with direct actions. Category pages list all relevant profiles; individual listings link to matching comparisons. | Expand beyond initial coverage and toward the blueprint’s 60–100 profiles, secure more business photos, and arrange an owner-reviewed correction workflow. |
| Calendar | 10 reviewed event records and 12 dated sessions in the manifest; event pages, calendar downloads, and date/city/type/admission filters. Three venue guides; Today, Weekend and Free discovery pages. Past sessions remain separate from upcoming ones. | Expand toward 30–50 future verified occurrences and decide who checks for cancellations and schedule changes. The current inventory is not 12 guaranteed future events. |
| Guides and resources | Static editorial homepage, two city itineraries, and six resource pages including official weather, services, jobs and housing link-outs. | Expand original local coverage as needed rather than copying feeds or competitor listings. |
| Accessibility and finding pages | Shared desktop and mobile menu, keyboard skip link, static category links, searchable content, sitemap and branded HTTP 404. | Repeat phone, keyboard and assistive-technology checks after the domain switch. This is not an accessibility certification. |
| Corrections and submissions | Prepare and download a draft on the visitor’s device. | No submission endpoint, inbox, public profile claims or private data collection. Select a reviewer and approve a private provider plus retention rules before enabling delivery. |
| Newsletter and commercial products | None are presented as active. | Decide whether to launch a newsletter or a clearly identified sponsor pilot; no accounts, ads, quote routing or billing are live. |

## Recommended launch order

1. **Domain first.** Confirm who can edit DNS and whether the apex or `www` is the preferred address. Use [GitHub’s custom-domain setup and verification guide](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/about-custom-domains-and-github-pages). Review the planned DNS changes without touching mail records. Once the destination is approved, use the same base URL in `site.json`, regenerate the event calendar files, 404 links and sitemap, and verify redirects, HTTPS and a nested 404 before announcing the address.
2. **Corrections next.** Choose the person who will review fixes, then approve an inbox or provider and retention rules. The directory can launch without visitor submissions if the draft-only state remains explicit.
3. **Newsletter or sponsorship later.** Approve the provider and operating process before collecting email addresses or selling placement. For Uploadcare, supply one public delivery URL to verify; current public images do not rely on it.

## Repeatable release checks

- Run `python3 -B scripts/preflight.py` locally for generated outputs, page metadata and internal links, directory membership and search, calendar expiry and cancellation, and download-only drafts.
- Run `python3 -B scripts/check-preview.py` after deploy. Its public HTTP checks compare the directory and search profiles with the repository, verify all comparison guides, and test the event calendar, site sitemap, draft-only policy and actual nested HTTP 404. It does not exercise device gestures or submit data.
- When the custom host is ready, use `--base https://your-approved-host/` for a read-only candidate check. Once `site.json` is updated, rerun without the flag and inspect the hosted links from a phone. See [Operator handoff](OPERATOR-HANDOFF.md) for source review and provider decisions.
