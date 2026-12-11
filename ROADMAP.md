# Build roadmap

This is the implementation checklist for All About Huntsville & Madison County. The Homely Huntsville audit informs the feature list, not the design, copy, or listings. Keep the public site buildless on GitHub Pages: root `index.html`, relative internal URLs, no WordPress, and no browser-side secrets. Keep the supplied logo and palette.

- [x] Branded responsive homepage
- [x] Directory starter: original alphabetical listings, keyword/city/category filters, shareable URLs, and official-source links
- [x] Directory navigation: six top-level category guides, the bike-shop specialty guide, two city indexes, and individual profiles with official contact and directions
- [x] Public contribution guidance and device-only draft downloads for listings, corrections, and events; editorial review checklist
- [x] Four-business comparison guides for barbecue, coffee and brunch, bike shops, garage door services, heating and cooling, glass and shower doors, indoor family outings, and parks and walking routes; linked to individual profiles and the appropriate city and category pages
- [x] Responsive comparison index groups guides by reader intent, links from the homepage and refreshes from the guide data.
- [x] One reviewed directory listing file drives both city hubs, search, and filter counts; service areas are distinct from visit locations.
- [ ] Directory operations: activate approved private intake, add independently verified listings, and source more cleared photos
- [x] Calendar launch: organizer-verified sessions, date/city/type/admission filters, shareable URL state, detail pages, calendar downloads and expired dates archive
- [x] Event discovery: Today, Weekend and Free admission pages, plus an Orion arrival guide tied to the same event data
- [x] Reviewed event manifest regenerates calendar cards, details and ICS; duplicate/offset validation and synthetic update tests
- [ ] Calendar operations: approved source intake, regular refresh, corrections, and monitoring for event changes
- [x] Editorial homepage and Huntsville and Madison guide hubs, with original itineraries, upcoming event highlights, and links from both city directories
- [x] Browser-side search across listings, guides, and active events; keyboard controls, filters, empty states, and expired-event exclusion
- [ ] Media across listings, events, and guides, with alt text, rights, and credits
- [ ] Editorial submission, review, and corrections; never put private form responses in the repository
- [ ] Newsletter and sponsor entry points; keep disabled until an approved provider and workflow are in place
- [ ] Sitemap, page metadata, structured data where supported, mobile and accessibility checks, and broken-link checks
- [ ] Editorial operations: source discovery, duplicate detection, date and link checks, image review, publishing, and expiry handling. Keep human review for submissions and factual changes. Document launch dependencies rather than simulating them.

For each increment, check the latest `main`, test the change, merge without rewriting history, and verify Pages separately. Keep source attribution and only publish confirmed facts.

## Uploadcare media

**Status:** No Uploadcare project is connected. No production keys are needed to display an already published CDN image. The logo stays in the repository so it never depends on an outside service.

1. **Display test:** In the intended Uploadcare project, upload a rights-cleared test photo through the dashboard. Provide the public delivery URL shown for the image, plus descriptive alt text and any credit. Verify an anonymous GET, confirm the correct image, then place it on one relevant page with a sensible size, dimensions, and a text alternative. Retain the approved CDN URL and credit with the listing. Do not use guessed project hostnames.
2. **Authenticated uploads:** If staff need to upload without the dashboard, use an editor-only interface or job separate from GitHub Pages. Store the project secret in that environment's protected secret store. Issue short-lived, operation-limited credentials only after authenticating the editor. Restrict types and size, review the image and rights before publication, and test that unauthenticated uploads are denied once signed uploads are enforced.
3. **Publishing boundary:** Pages receives only approved public delivery URLs and media metadata. Never put a secret, signing endpoint without authentication, private asset, or arbitrary public upload form into this repo. A public project key identifies a project and is not proof the caller is authorized. Do not change project-wide upload security settings until existing upload clients and their migration are checked.

Reference: [Uploadcare signed uploads](https://uploadcare.com/docs/security/secure-uploads/).

- [x] Offline editorial review queue, source register, and consolidated release preflight. Scheduled source fetching and public auto-publishing remain off.
