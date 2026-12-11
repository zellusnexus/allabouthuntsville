# allabouthuntsville
## Contributions

The [editorial workflow](EDITORIAL.md) covers publication checks and the setup required before online intake opens. Contribution tools currently create a device-only draft and do not submit anything.

## Search and sitemap maintenance

GitHub Pages still serves the checked-in HTML directly. After changing listings, guides, or events, run `python3 scripts/build-index.py` to regenerate the search index and sitemap. Run `python3 scripts/build-index.py --check` and `node scripts/test-search.cjs` to validate. No packages or build step are required on the host. The sitemap uses the verified GitHub Pages preview base; after the custom domain is live, regenerate with `--base` using that exact URL. Individual event details remain reachable through the calendar but are omitted from the evergreen sitemap.

See the [launch checklist](LAUNCH.md) for what is live versus still planned.
