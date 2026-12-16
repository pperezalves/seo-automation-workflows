# SEO Automation Workflows

Run a post-release check against a baseline crawl. The output is a CSV queue ordered by severity and prior clicks. Each row includes a suggested owner and one verification step.

## Try it

Use Python 3.9+ and run `python3 regressions.py` for a fictional hotel release.

```text
priority,baseline_clicks,url,finding,owner,verify
P1,940,https://example.org/book,HTTP 404,Engineering,Verify target and internal links
P1,310,https://example.org/spa,Lost indexability,SEO,Inspect headers and rendered directives
P2,640,https://example.org/rooms,Canonical changed,SEO,Compare intended target and live canonical
P2,24,https://example.org/guide,Missing from export,SEO,Check crawl scope and fetch URL
```

The guide is absent from the second export. Verify scope before opening a broken-page ticket. A missing row has no observed HTTP status.

## Repeat after a deployment

1. Save both crawls with identical seeds, parameters, user agent and rendering settings. Map fields to `url,status,indexable,canonical,clicks`. Use absolute URLs, numeric HTTP status, yes/no labels and integer clicks from a consistent reporting window.
2. Run `python3 regressions.py before.csv after.csv > queue.csv`. Keep private exports and reports outside the repository.
3. Review planned redirects and excluded pages against the release log. P1 covers newly observed HTTP errors on previously healthy pages and lost indexability on live pages. P2 covers other status changes from 200, changed canonicals and missing URLs.
4. Recheck the affected URLs after deployment. Compare against the original baseline and attach the evidence before closing a ticket.

## Additional workflows

- **Structured data** — save two JSON-LD snapshots and run [Schema Drift Monitor](https://github.com/pperezalves/schema-drift-monitor).
- **AI reporting** — label response samples and run [AI Citation Gap Analysis](https://github.com/pperezalves/ai-citation-gap-analysis).

The script compares exact URL strings and ignores newly discovered URLs. It does not crawl sites, send alerts or create tickets.

---
[Patricia Perez](https://github.com/pperezalves) · International SEO & AI Search
