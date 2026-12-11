# Operator handoff

The public [GitHub Pages preview](https://zellusnexus.github.io/allabouthuntsville/) is a static site. The custom domain, intake, newsletter and commercial products are not connected.

## Maintain what is live

1. Run `python3 scripts/editor-review.py` before a roundup or release. It flags sessions in progress, today, or within 48 hours and official links whose recorded check is at least 30 days old. Open the listed first-party pages and confirm status, times, admission and parking. The report is offline; it does not confirm that a link still works or email anyone.
2. The same command with `--format json` includes all resource links and a source register derived from the reviewed public records. This is a manual verification register, not permission to ingest a feed.
3. Edit reviewed records only, regenerate the event and resource pages as needed, apply shared navigation to new pages, then regenerate search. Run `python3 scripts/preflight.py` before merging. Run `python3 scripts/check-preview.py` after GitHub publishes the commit.
4. Keep collecting site photo rights and source records. Use permission-cleared storefront photos where available; otherwise label illustrations or neighborhood images accurately.

## Decisions before turning features on

| Decision | What is needed | Safe default while pending |
| --- | --- | --- |
| Production domain | Confirm who controls DNS and the preferred apex or www address. Review existing mail records and proposed changes before switching; use `site.json` for the public URL. | Leave current DNS and public preview alone. |
| Event/listing corrections | Designate an approved private intake provider or mailbox, the reviewer, and initial access and retention rules. | Local draft download only; no personal data collected. |
| Newsletter | Name the approved publication/account, editor, and sending schedule. | No sign-up form, hidden opt-in, or sending. |
| Uploadcare delivery | Provide one copied public project delivery URL to verify. Keep any API secret outside the public repository. | Reference currently verified image URLs; the supplied logo is hosted locally. |
| Sponsor/lead pilot | Decide whether to start with one labeled sponsor placement before dealing with quotes, accounts or payments. | No sponsors, quote routing, billing, or accounts presented as live. |

The [launch checklist](LAUNCH.md) distinguishes the public preview, the outstanding content/coverage backlog, and later product phases. These commands do not schedule any external fetch, message, merge or publish event.
