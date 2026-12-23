# Command line
<!-- agent-hint
covers: flags of python -m sitemapper
source: sitemapper/__main__.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: discovery.md
-->

```bash
python -m sitemapper <url> [options]
```

| Flag | Default | Meaning |
| :--- | :--- | :--- |
| `--crawl` | off | Crawl the pages. Without it, only discovery |
| `--max-pages N` | 200 | Pages to get |
| `--max-depth N` | 3 | Steps from a start address |
| `--no-same-domain` | off | Follow links to all hosts |
| `--json FILE` | none | Write the result |
| `--dot FILE` | none | Write DOT text, only with `--crawl` |
| `--flaresolverr URL` | none | Server address |
| `--timeout S` | 30 | Limit of each direct request |

---
[← Prev](transport.md) · [Home](index.md)
