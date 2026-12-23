# Transport
<!-- agent-hint
covers: environment variables and arguments
source: sitemapper/transport.py, sitemapper/sitemapper.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: crawl_graph.md
-->

Requests go through `CloudflareSession` of [unblock_requests](https://github.com/LeMetadatarr/unblock_requests).

| Variable | Meaning |
| :--- | :--- |
| `SITEMAPPER_FLARESOLVERR_URL` | Server address. Alone, it sends all requests through the server |
| `SITEMAPPER_FLARESOLVERR_FALLBACK` | `1`: use the server only for a blocked request |
| `SITEMAPPER_WAYBACK_FALLBACK` | `1`: use the Internet Archive when the live request fails |
| `SITEMAPPER_TRANSPORT` | `requests`, `curl_cffi`, `wayback` or `flaresolverr` |
| `SITEMAPPER_PROXY_ON_429` | `1`: send a request that got a 429 again through rotating free proxies |

`SITEMAPPER_PROXY_ON_429` needs `anon_requests`, from the extra `anon`. sitemapper does not import it: `unblock_requests` does. A request with a credential does not go through the proxies.

```py
from sitemapper import Sitemapper, make_session

sitemapper = Sitemapper(flaresolverr_url="http://localhost:8191", flaresolverr_fallback=True,
                        wayback_fallback=True, timeout=60.0)
session = make_session(flaresolverr_url="http://localhost:8191")
```

`timeout` is the limit of each direct request, 30 seconds by default. A request through the FlareSolverr server has the time for one solve and 30 seconds more: 90 seconds at the start. Give it to `Sitemapper(...)`, or to the functions `discover(url, timeout=60.0)` and `crawl(url, timeout=60.0)`. The two methods of a `Sitemapper` do not take it.

---
[← Prev](crawl_graph.md) · [Home](index.md) · [Next →](cli.md)
