# AGENTS.md

sitemapper reads `robots.txt` and sitemaps of a site, and crawls it into a link graph.

| Path | Content |
| :--- | :--- |
| `sitemapper/discovery.py`, `robots.py`, `sitemap.py` | Passive discovery |
| `sitemapper/crawler.py`, `graph.py` | Crawl and graph |
| `sitemapper/sitemapper.py` | `Sitemapper` and the two functions |
| `sitemapper/__main__.py` | Command line |
| `sitemapper/transport.py` | HTTP session |

Setup and tests:

```bash
uv venv
uv pip install --prerelease=allow -e ".[test]"
.venv/bin/pytest
```

The default run leaves out the tests with the marker `live`, which use the network.

Rules:

- Never edit `sitemapper/version.py`.
- Test a parser with a text, without a request.
