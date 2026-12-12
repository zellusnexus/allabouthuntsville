# Directory patterns and implementation

Reviewed on December 11, 2026. The aim is to reproduce a useful visitor journey, not another publisher’s layout, ranking or assets.

| Reference | Observed strategy | Our implementation |
| --- | --- | --- |
| [Business gateway](https://homelyhuntsville.com/business/) | Search and popular categories help visitors choose a service. A quote-matching route sits alongside directory discovery. | Put category browsing ahead of the searchable index. Show site-owned art and route each developed topic to an editorial category page. No quotes or personal information collection yet. |
| [Bike-shop guide](https://homelyhuntsville.com/business/shopping/bike-shops-huntsville-alabama/) | Mixes rankings, area, comparison, tips, and the underlying list. | Offer a short, unranked comparison by city and practical questions to ask; link to individual profiles and related categories. |
| [Home-service archive](https://homelyhuntsville.com/single-category/home-service/?directory_type=general) | Filterable inventory complements editorial guides. | Preserve a keyword/city/category index with linkable filters. Do not add radius, pricing, ratings or hours without a reliable data source. |
| [Individual profile](https://homelyhuntsville.com/directory/trailhead/) | Gives a business its own page separate from the broad topic. | Put factual address, directions, official website and a clear route back to the category on a distinct URL. Make the profile useful on its own. |

## Acceptance checks for each category

- Start from the directory and reach the category without searching. A category guide must not be merely a renamed index.
- From the category, open every displayed profile. Verify directions and first-party sources, and link back to both the category and directory.
- Add an original comparison, practical visitor guidance, or a locally relevant explanation. Keep any paid placement labeled and do not imply rankings or endorsements.
- Use only owner-supplied, licensed, or otherwise permission-cleared business photos. Record source, rights, credit, and alt text with the asset. Until then, label illustrations; never imply one is a shop photo.
- Check all project-relative links on GitHub Pages. Keep the user’s saved branding and keep the site buildless.

Pilot: local shops → bike shops → Bicycle Cove and Trailhead. The other gateway tiles lead to working filtered views until their category guides are ready. The pilot contains original SVG illustration, not third-party photography.

Second path: [Outdoors](directory/outdoors/) contrasts a garden, a recreation park and a rocky preserve instead of repeating the directory list. [Photo source](https://commons.wikimedia.org/wiki/File:Huntsville_Botanical_Garden.jpg): Scott (2008), CC BY-SA 2.0. The displayed photograph is Wikimedia’s 960px derivative, not a new photo or evidence that an exhibit is currently open. The photo and credits are present on the category and garden profile.

Third path: [Home services](directory/home-services/) helps someone start with a repair type and opens independent profiles with first-party contact information. Each service-area provider is distinguished from the glass retail shop. No claim of rankings, live pricing, sponsorship or quote routing.

Fourth path: [Food & drink](directory/food-drink/) is a Madison starter guide with two branch-specific restaurant profiles and a link to the Outdoors guide. The category photo is a [2024 downtown Madison neighborhood view](https://commons.wikimedia.org/wiki/File:Madison_Alabama_Downtown_2024.jpg), by Republic of Selmaria, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), displayed as Wikimedia's resized derivative. It does not depict either restaurant specifically.

Fifth path: [Arts & learning](directory/arts-learning/) pairs Lowe Mill’s studios with Madison Public Library programs and makerspace information. Reciprocal profile links distinguish the main mill from Trailhead’s separate west-side building at the same street address. The [historic image](https://commons.wikimedia.org/wiki/File:Lowe_Mill_Huntsville_Oct_2011_01.jpg) is by Chris Pruitt (2011), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/); the Wikimedia resize is not an entrance guide.

Sixth path: [Local shops](directory/local-shops/) is a parent category, not a listings filter. It opens a bookstore profile or the bike-shop specialty guide; the bike guide links back. Store hours and event registration are left to the shop’s official sources. Storefront artwork is illustrative, not a photo of either business.

Seventh release: [Health & wellness](directory/health-wellness/) completes the six top-level directory categories. Two new organization listings give the guide three distinct purposes: dental appointments, fitness programs, and the county public health office. [Huntsville](directory/huntsville/) and [Madison](directory/madison/) now have standalone city indexes with links to matching profiles, category guides, and the searchable directory. These navigational routes work without JavaScript.

Food expansion: the existing food route now covers Huntsville and Madison, with dedicated Barbecue and Coffee & brunch guides, five additional first-party branch profiles and city links. Neighborhood photography is credited and does not stand in for a real restaurant photo. The directory now contains 21 listings.

## Search-focused category landing pages

Use one clear topic and geography per page; include natural language in the title, heading and introduction. Present four distinct editorial business picks for different needs, not four branches. Give each choice a reason grounded in official menus or services, then link actual locations, related categories, and the broader directory. State review criteria and check date; do not imply customer ratings, sponsor neutrality, personal visits, or a ranking without evidence. Begin with Barbecue and Coffee & brunch; the editable records are in directory/editor-picks.json. Run the category generator, regenerate search, and run preflight after an edit.

When a verified Zellus client is deliberately prioritized, say so adjacent to the pick. Use factual reasons to choose it; don’t imply its placement came from ratings or an independent comparison. LawLers is first on Barbecue and is identified as a Zellus Marketing client in the card and FAQ.

## Business category pages (SEO URL structure)

Reviewed December 12, 2026 against the reference site's homepage. We follow its **URL and page structure**, not its text, styling, rankings, ratings or images:

| Reference pattern | Our pages |
| --- | --- |
| `/business/` hub with search, stats, grouped category columns with counts, and a “list your business” call to action | [`business/`](business/) |
| Home services at `/business/<service>/` (e.g. `plumber`, `hvac`, `garage-door-repair-huntsville-alabama`) | `business/plumber/`, `business/hvac/`, `business/garage-door-repair-huntsville-alabama/`, `business/glass-shower-doors-huntsville-alabama/` |
| Groups at `/business/<group>/<service>-huntsville-alabama/` | `business/shopping/…`, `business/activities/…` |
| Food at `/food/<dish>-huntsville-alabama/` | `food/bbq-…`, `food/pizza-…`, `food/coffee-shops-…` |
| City hubs at `/business/<city>-al/` | `business/huntsville-al/`, `business/madison-al/` |
| One page per business at `/directory/<slug>/` | already in place |

Each category page has a keyword title and H1 ("Plumbers in Huntsville, AL"), visible breadcrumbs, business cards, an at-a-glance table, a "How we chose" note, FAQs, related categories and a full category browser. Pages carry a canonical URL, Open Graph tags and JSON-LD: CollectionPage, ItemList of LocalBusiness subtypes, FAQPage and BreadcrumbList. Profiles carry LocalBusiness and BreadcrumbList data. The homepage declares WebSite with SearchAction plus Organization.

The older `directory/<guide>/` comparisons stay online, but point their canonical URL at the matching business page and are left out of the sitemap, so search engines see one URL per topic. Order is editorial, not a rating. Do not add star ratings or review counts without a licensed data source.

Edit categories in `business/categories.json`, then run `python3 scripts/build-business.py`. Canonical URLs use `site.json`, so regenerate after the domain changes.
