"""``flaresolverr`` mode: the browser of the solver wraps a text or XML file in a
page of its own. The pages here have the form that FlareSolverr 3.5.2 gives."""
from json import dumps

import pytest
import requests

from sitemapper.discovery import discover
from sitemapper.sitemap import fetch_sitemaps
from sitemapper.transport import make_session

SITE = "https://example.com"
ROBOTS = f"User-agent: *\nDisallow: /private\nSitemap: {SITE}/sitemap.xml\n"
URLSET = ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          f"<url><loc>{SITE}/a?x=1&amp;y=2</loc><lastmod>2026-01-02</lastmod></url>\n</urlset>")


def text_view(text: str) -> str:
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return ('<html><head><meta name="color-scheme" content="light dark"></head><body>'
            f'<pre style="word-wrap: break-word; white-space: pre-wrap;">{text}</pre></body></html>')


def xml_view(xml: str) -> str:
    return ('<html xmlns="http://www.w3.org/1999/xhtml"><head><style id="xml-viewer-style">'
            "div.folder &gt; span.hidden { display:none; }</style></head><body>"
            f'<div id="webkit-xml-viewer-source-xml">{xml}</div>'
            '<div class="pretty-print"><span>&lt;urlset&gt;</span></div></body></html>')


@pytest.fixture
def solver(monkeypatch):
    """The solver at the network edge. ``pages`` holds its answer for each address."""
    pages, errors = {}, {}

    def post(url, json, timeout):
        reply = requests.Response()
        reply.url = url
        if errors:
            reply.status_code = 500
            reply._content = dumps({"status": "error", "message": errors["message"]}).encode()
        else:
            reply.status_code = 200
            reply._content = dumps({"status": "ok", "solution": {
                "response": pages.get(json["url"], "<html><head></head><body></body></html>"),
                "status": 200}}).encode()
        return reply

    monkeypatch.setenv("SITEMAPPER_TRANSPORT", "flaresolverr")
    monkeypatch.setattr(requests, "post", post)
    return pages, errors


def run():
    return discover(SITE, make_session(flaresolverr_url="http://solver.test", wayback_fallback=False))


def test_the_first_line_of_robots_counts(solver):
    pages, _ = solver
    pages[f"{SITE}/robots.txt"] = text_view(ROBOTS)
    result = run()
    assert [g.user_agents for g in result.robots.groups] == [["*"]]
    assert not result.robots.is_allowed(f"{SITE}/private")
    assert result.robots.raw_text == ROBOTS and result.blocked is False


def test_a_robots_that_starts_like_a_declaration_stays_whole(solver):
    pages, _ = solver
    body = "<?xml sitemap below\n" + ROBOTS + "# really?>\n"
    pages[f"{SITE}/robots.txt"] = text_view(body)
    result = run()
    assert result.robots.raw_text == body
    assert not result.robots.is_allowed(f"{SITE}/private")


@pytest.mark.parametrize("view", [xml_view, text_view], ids=["xml-viewer", "text-view"])
def test_a_sitemap_in_the_view_of_the_browser_is_read(solver, view):
    pages, _ = solver
    pages[f"{SITE}/sitemap.xml"] = view(URLSET)
    result = run()
    assert [(u.loc, u.lastmod) for u in result.urls] == [(f"{SITE}/a?x=1&y=2", "2026-01-02")]
    assert [s.error for s in result.sitemaps] == [None]


@pytest.mark.parametrize("encoding", ["ISO-8859-1", "windows-1252", "UTF-16"])
def test_the_text_view_reads_a_declared_encoding_like_a_direct_read(solver, encoding):
    """The browser has decoded the file, so its declaration no longer holds."""
    pages, _ = solver
    address = f"{SITE}/sitemap.xml"
    source = (f'<?xml version="1.0" encoding="{encoding}"?>\n'
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
              f"<url><loc>{SITE}/café</loc></url></urlset>")

    class Direct:
        def get(self, url, timeout=None):
            reply = requests.Response()
            reply.status_code, reply.url, reply._content = 200, url, source.encode(encoding)
            return reply

    def read(session):
        sitemap, = fetch_sitemaps([address], session)
        return sitemap.error, [u.loc for u in sitemap.urls]

    pages[address] = text_view(source)
    direct = read(Direct())
    assert direct == (None, [f"{SITE}/café"])
    assert read(make_session(flaresolverr_url="http://solver.test", wayback_fallback=False)) == direct


@pytest.mark.parametrize("message, blocked", [
    ("Error: Error solving the challenge. Cloudflare has blocked this request. Probably your "
     "IP is banned for this site, check in your web browser.", True),
    # the solver gives this message for every page that takes too long
    ("Error: Error solving the challenge. Timeout after 60.0 seconds.", False),
])
def test_a_solver_that_gives_up(solver, message, blocked):
    _, errors = solver
    errors["message"] = message
    assert run().blocked is blocked
