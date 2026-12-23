# Discovery
<!-- agent-hint
covers: SiteDiscovery, Robots, Sitemap, limits
source: sitemapper/discovery.py, sitemapper/robots.py, sitemapper/sitemap.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: quickstart.md
-->

`discover` gets `robots.txt`, then each sitemap that it names and `/sitemap.xml`. A sitemap index adds its children to the list. Files with gzip are unpacked.

## `SiteDiscovery`

`base_url`, `blocked`, `robots`, `sitemaps`, `urls` (each address one time), `url_count`, `summary()`, `to_dict()`. `to_dict` holds the first 20 addresses.

## `Robots`

`sitemaps`, `crawl_delay` (the first one in the file), `groups`, `raw_text`, `is_allowed(url, user_agent="*")`.

## `Sitemap` and `SitemapUrl`

`Sitemap`: `url`, `urls`, `child_sitemaps`, `is_index`, `error`. `SitemapUrl`: `loc`, `lastmod`, `changefreq`, `priority`.

## Limits

| Setting of `Sitemapper` | Default |
| :--- | :--- |
| `max_sitemaps` | 50 |
| `max_urls` | 50,000 |

`fetch_sitemaps` alone has a default of 10,000 addresses.

## What to check

- `blocked` is `True` for a `robots.txt` with status 200 whose first 1500 characters hold the text of a block page, and when the session raises its `bot challenge served` error for it. A status 403 without such a page gives `blocked=False` and empty rules, and empty rules allow all. Comments are left out of the block page check when those 1500 characters are not a web page, and have a `User-agent` line or hold only comments and `Sitemap` lines.
- A sitemap that failed stays in `sitemaps` with `error` set. The count "Sitemaps found" of `summary()` does not include it.

---
[← Prev](quickstart.md) · [Home](index.md) · [Next →](crawl_graph.md)

## A solver or a browser service

In `flaresolverr` and `browserless` mode a browser fetches each file, and it wraps a text or XML file in a page of its own. `discover` takes the file out of that page. A browser applies the XSL style sheet of a sitemap that names one (`xml-stylesheet`). The reply then does not hold the XML, and the sitemap has an `error`.

`blocked` is also `True` when FlareSolverr answers that the site has blocked the request. A solve that times out leaves `blocked` as `False`, because FlareSolverr gives that message for every slow page.
