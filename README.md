# Career Momentum | article infrastructure

Static GitHub Pages website, same original navy/blue/amber palette. This separate branch does not change the current live deployment. Public source: base bbd4ca5. It adds three service landing pages, /insights/, latest notes on home, search and topic filter, individual HTML pages, sources, table of contents, related articles, RSS and generated sitemap. The empty hub is noindex until the first approved article. No actual articles have been approved or published.

## Author workflow

1. Draft **outside this public repository** (e.g. a private document or local sibling folder). Never put confidential drafts, student details, credentials, cookies or private reports into Git.
2. Prepare JSON in the format below. Verify claims/links, obtain author and any necessary case consent, review the topic, title and exact contents.
3. Preview from a separate directory: `python scripts/build_content.py --preview ../drafts/post.json --output ../career-preview`. Output must not exist and must be outside the repository. It has noindex articles and no preview post enters RSS or sitemap. Serve only on loopback: `python -m http.server 8000 --bind 127.0.0.1 --directory ../career-preview`.
4. After explicit editorial approval, set status to published and copy it to content/published/<slug>.json. **Only approved public content** belongs here. A technical status field is not editorial approval.
5. Run `python scripts/build_content.py`, `python -m unittest discover -s tests -p 'test_content.py' -v`, and inspect homepage, article, feed and sitemap. Commit sources and generated files on a review branch. The CI checks regeneration is deterministic. Keep the slug stable; changing or deleting it requires a deliberate redirects/removal decision.
6. For publishing, use the normal reviewed GitHub Pages merge/deploy process; the owner should verify canonical/HTTPS, Cloudflare rules and Search Console property after deployment. No automatic submission to external platforms and no automatic deployment workflow was added.

JSON example (schema demonstration, not an editorial topic or publishable advice):
```json
{
  "slug": "example-local-draft",
  "title": "Synthetic layout example",
  "summary": "A short, accurate description for the card and search result.",
  "topic": "Career exploration",
  "author": "Keshaav Garg",
  "date": "2026-12-23",
  "updated": "2026-12-23",
  "status": "draft",
  "sections": [
    {"heading": "Example section", "paragraphs": ["Write reviewed content here."]}
  ],
  "sources": [{"label": "CBSE official website", "url": "https://www.cbse.gov.in/"}]
}
```

Topics supported: Stream selection, Career exploration, Parents & families, College planning, Career assessments. Text is escaped, URLs are validated, author is constrained to the existing site owner, dates and status are checked, duplicate slugs fail. A future verified editorial author can be configured explicitly. No database, paid CMS, JavaScript rendering requirement or credentials. No AI-generated claims inserted into published posts. Source URL references are not auto-verified by the build; editorial review is required.

## SEO and release boundaries

- Stable topic-first homepage title and H1; original colour scheme and existing booking JavaScript retained. All service cards are now crawlable HTML links. No live lead sent during validation.
- Canonical URLs, description, headings, social cards, BlogPosting JSON-LD, human-readable dates, RSS, assets crawlable in repo robots.txt, noindex error page and canonical-only sitemap.
- Google already indexed the existing live homepage. No guarantee of ranking or rich results. Refer to [Google article schema](https://developers.google.com/search/docs/appearance/structured-data/article) and [sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap).
- HTTPS redirect must be enabled by repository/hosting owner, not by this static code. Check Cloudflare-managed robots and render inspection after deploy. Real callback delivery, privacy terms and actual service age range/claims require owner verification before wider traffic. The site still uses the existing third-party callback integration, untouched by this branch.
- External platform accounts, topics, outreach and backlink strategy remain separate. Use the dedicated Chrome profile for Career Momentum and leave DJ's Edge personal sessions untouched.
