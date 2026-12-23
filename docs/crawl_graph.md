# Crawl and link graph
<!-- agent-hint
covers: crawler options, LinkGraph, Node
source: sitemapper/crawler.py, sitemapper/graph.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: discovery.md
-->

`crawl(base_url, ...)` runs discovery, then gets pages breadth first.

| Parameter | Default | Meaning |
| :--- | :--- | :--- |
| `max_pages` | 200 | Pages to get |
| `max_depth` | 3 | Steps from a start address |
| `same_domain` | `True` | Follow only the host of `base_url`, with or without `www.`. `False` follows all hosts, and counts each as internal |
| `use_sitemap` | `True` | Start also from the addresses of the sitemaps |
| `respect_robots` | `True` | Apply `Disallow` and `Crawl-delay` |
| `delay` | `None` | Seconds between pages, in place of `Crawl-delay` |

The addresses of the sitemaps are start addresses. With `same_domain`, an address of another host is not crawled: it is an external node. So when the start address redirects to a new domain, the pages of its sitemaps count as external. When the start addresses to crawl are `max_pages` or more, the crawl gets no linked page. Set `use_sitemap=False` to follow the links.

A request that fails gives status 0. Links to files such as images, `.css` or `.pdf` are left out.

## A made-up site

`sitemapper.crawler.crawl` takes a session and runs no discovery.

```python
from sitemapper.crawler import crawl

PAGES = {
    "https://site.test/": '<title>Home</title><a href="/a">a</a><a href="https://other.test/">o</a>',
    "https://site.test/a": "<title>A</title>",
}


class Reply:
    status_code = 200
    headers = {"Content-Type": "text/html"}

    def __init__(self, text):
        self.text = text


class MadeUp:
    def get(self, url, **kwargs):
        return Reply(PAGES[url])


graph = crawl("https://site.test/", MadeUp())
print(sorted(graph.internal))
print(graph.domains())
```

```text
['https://site.test/', 'https://site.test/a']
{'other.test': 1}
```

## `LinkGraph`

`nodes`, `adjacency`, `internal`, `external`, `edges()`, `domains()`, `to_dict()`, `to_json(indent=2)`, `to_dot()`, `summary()`.

A `Node` has `url`, `internal`, `depth`, `status`, `content_type` and `title`. `LinkGraph.to_dict()` adds `out_degree` and `in_degree` to each node. In `Node.to_dict()` both are always 0. Draw the DOT text with `dot -Tsvg graph.dot -o graph.svg`.

---
[← Prev](discovery.md) · [Home](index.md) · [Next →](transport.md)
