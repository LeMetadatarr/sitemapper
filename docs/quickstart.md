# Quickstart
<!-- agent-hint
covers: discover, crawl, Sitemapper
source: sitemapper/sitemapper.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: discovery.md
-->

All calls on this page send requests to the site.

```py
from sitemapper import Sitemapper, crawl, discover

info = discover("https://www.python.org")
print(info.summary())

graph = crawl("https://www.python.org", max_pages=20, max_depth=1, delay=1.0)
print(graph.summary())
```

| Call | Result |
| :--- | :--- |
| `discover(url)` | `SiteDiscovery`, without a request for a page |
| `crawl(url)` | `LinkGraph` |
| `Sitemapper(...)` | The same two methods with your settings |

A `Sitemapper` keeps the result of `discover` for each address. Its method `discover(url, force=True)` reads it again. The functions `discover` and `crawl` share one `Sitemapper`, so a second `discover` of an address gives the kept result. The function `discover` has no `force`: use a `Sitemapper` to read an address again.

---
[← Prev](index.md) · [Home](index.md) · [Next →](discovery.md)
