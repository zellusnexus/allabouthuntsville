# Editorial workflow

**Live today:** public listing, event and correction guidance plus a device-only draft download. The site does not receive messages or files. Do not publish a submission button or a promise of review until a real receipt path and reviewer are approved.

## Review a draft before publication

1. Keep drafts and any contact information in an approved private queue, not in the public repository or search index. Keep the official public source and date checked with the record.
2. Verify the exact branch, address, city, category and public contact independently. For a correction, compare the current site and the primary source before changing the page. Use your own wording. Check for an existing listing before adding another.
3. For events, verify the organizer, status, location and individual session dates. Store each start and end with the right time-zone offset. Check admission, parking and registration separately. A free-admission event can still charge for parking.
4. Record photo provenance individually: title or subject, creator, source URL, license or permission, changes made, credit and alt text. Do not copy a competitor’s photos, assume a business website licenses its assets, or present an illustration as a real storefront.
5. Publish only the approved public copy. For a new event, edit the canonical manifest, and regenerate the calendar, details, and session downloads. Regenerate search and sitemap, run the checks below, then verify GitHub Pages separately. A merge is not proof that the public site updated.

## Before opening online intake

- Confirm the receiving mailbox or private provider project and who reviews it. Keep secrets in the provider or a protected environment, not in the public repo.
- Agree what public information is required and whether a private reply address is necessary. Set retention, access, privacy notice, and deletion procedures before sending real forms to a provider.
- Configure spam filtering and rate limits. Keep file uploads off until signed uploads, type/size limits, moderation and reviewer access are in place.
- Verify with a synthetic submission: the recipient can receive it privately, the visitor sees a truthful confirmation, and no data appears on the public site. Test validation and provider outage states.
- Proposed automations after approval: deduplicate by official source and city; queue links that changed; verify ended or canceled sessions; check photo licensing records; route drafts to a human editor and publish only after approval. No intake automation is active.

## Release checks

```sh
python3 scripts/build-events.py
python3 scripts/build-events.py --check
python3 scripts/test-event-pipeline.py
python3 scripts/build-index.py
python3 scripts/build-index.py --check
node scripts/test-search.cjs
node scripts/test-draft.cjs
```

For a source register and review queue, run `python3 scripts/editor-review.py` (use `--format json` for all records). Run `python3 scripts/preflight.py` as the unified release check. See the [operator handoff](OPERATOR-HANDOFF.md) for decisions pending before intake or production publication.

## Directory comparisons

Use a consistent reader-focused basis for selection and order. Describe what each place offers without implying firsthand reviews or objective rankings. Review any proposed relationship-based promotion separately before publishing or presenting it as independent. Never invent a paid placement or sponsorship.
