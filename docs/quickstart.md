# Quickstart

## Install

Install from a clone. Do not install `sitemapper` from PyPI: that is another project.

```bash
git clone https://github.com/LeMetadatarr/sitemapper
cd sitemapper
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
uv pip install --prerelease=allow ".[stealth]"   # recommended: adds curl_cffi TLS impersonation
uv pip install --prerelease=allow ".[anon]"   # adds anon_requests
```

sitemapper does not import `anon_requests`. With `SITEMAPPER_PROXY_ON_429=1`,
`unblock_requests` uses it to send a request that got a 429 again through
rotating free proxies. A request with a credential does not go through them.

## Passive discovery (no crawl)

```python
from sitemapper import discover
info = discover("https://www.python.org")
print(info.summary())
# Sitemaps found: 1
# URLs in sitemaps: 342
# Crawl-delay: None
# ...
```

`discover()` fetches only robots.txt and the sitemaps listed there, plus
`/sitemap.xml`. No HTML pages are touched.

## Active crawl

```python
from sitemapper import crawl

graph = crawl("https://www.python.org", max_pages=50, max_depth=2)
print(graph.summary())
```

## CLI

```bash
# Passive discovery:
python -m sitemapper https://www.python.org

# Crawl and export:
python -m sitemapper https://www.python.org --crawl --max-pages 50 --json out.json --dot out.dot
```

---
[Home](../README.md) · [Discovery →](discovery.md)
