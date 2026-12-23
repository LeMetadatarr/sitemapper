# sitemapper
<!-- agent-hint
covers: what the package does, install, one example, links
source: sitemapper/__init__.py, sitemapper/sitemapper.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

sitemapper shows the structure of a site before you write a scraper for it. It reads `robots.txt` and the sitemaps, and it can crawl the pages into a graph of links.

## Install

Python 3.11 or later. Install from a clone. Do not install `sitemapper` from PyPI: that is another project.

```bash
git clone https://github.com/LeMetadatarr/sitemapper
cd sitemapper
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

The extra `stealth` adds `curl_cffi`, for the TLS fingerprint of a browser. The extra `anon` adds `anon_requests`, for [`SITEMAPPER_PROXY_ON_429`](docs/transport.md).

## Use

These commands send requests to the site that you name.

```bash
python -m sitemapper https://www.python.org
python -m sitemapper https://www.python.org --crawl --max-pages 20 --max-depth 1
```

## Without the network

The parsers take a text and a session of your own. These files are made up.

```python
from sitemapper import fetch_sitemaps, parse_robots

ROBOTS = """User-agent: *
Disallow: /private/
Crawl-delay: 2
Sitemap: https://site.test/sitemap.xml
"""
XML = b"<urlset><url><loc>https://site.test/a</loc></url></urlset>"


class Reply:
    content = XML

    def raise_for_status(self):
        pass


class MadeUp:
    def get(self, url, **kwargs):
        return Reply()


robots = parse_robots(ROBOTS)
print(robots.crawl_delay, robots.is_allowed("https://site.test/private/x"))
for sitemap in fetch_sitemaps(robots.sitemaps, MadeUp()):
    print([u.loc for u in sitemap.urls])
```

```text
2.0 False
['https://site.test/a']
```

## Documentation

| Page | Content |
| :--- | :--- |
| [Index](docs/index.md) | The reading order |
| [Quickstart](docs/quickstart.md) | First calls |
| [Discovery](docs/discovery.md) | `robots.txt` and sitemaps |
| [Crawl](docs/crawl_graph.md) | Crawler and link graph |
| [Transport](docs/transport.md) | Variables and arguments |
| [Command line](docs/cli.md) | Flags |

[`examples/`](examples/) has numbered scripts.

## Terms

You are responsible for the terms of each site that you read.

## Licence

Apache-2.0.
