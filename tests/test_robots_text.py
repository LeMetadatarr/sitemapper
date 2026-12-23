"""A ``robots.txt`` with a BOM, or with block page words in a comment."""
import codecs

import pytest
import requests

from sitemapper.discovery import discover

SITE = "https://example.com"
RULES = "User-agent: *\nDisallow: /private\n"


def served(body: bytes, encoding: str = "utf-8"):
    """A session whose ``robots.txt`` is *body*, decoded as *encoding*."""
    class Session:
        def get(self, url, timeout=None):
            reply = requests.Response()
            reply.url, reply.encoding = url, encoding
            found = url == f"{SITE}/robots.txt"
            reply.status_code, reply._content = (200, body) if found else (404, b"")
            return reply

    return Session()


@pytest.mark.parametrize("body", [
    "# 403 forbidden pages\n" + RULES,
    "  # we answer Access Denied to bad bots\n" + RULES,
    RULES + "Disallow: /x  # permission denied\n",
], ids=["first-line", "indented", "after-a-rule"])
def test_a_comment_is_not_a_block_page(body):
    result = discover(SITE, served(body.encode()))
    assert result.blocked is False
    assert not result.robots.is_allowed(f"{SITE}/private")


@pytest.mark.parametrize("body", [
    "# 403 forbidden pages\n",
    "# you have been blocked? mail us\n\nSitemap: https://example.com/s.xml\n",
], ids=["only-comments", "only-a-sitemap"])
def test_a_file_without_rules_and_with_such_a_comment(body):
    assert discover(SITE, served(body.encode())).blocked is False


@pytest.mark.parametrize("body", [
    "Access denied\n",
    "Error #1020: access denied\n",
    'Reference #18.\nYou have been blocked.\n',
    '<html><body style="color:#000">Access denied</body></html>',
    '<html><style>\n#main { color: red }\n</style><p># 403 Forbidden</p></html>',
    "\ufeff<html>\n# Access denied\n</html>",
])
def test_a_block_page_is_still_found(body):
    assert discover(SITE, served(body.encode())).blocked is True


def test_long_comments_do_not_bring_a_rule_into_the_checked_part():
    body = "User-agent: *\n" + "# mail us\n" * 200 + "Disallow: /access denied\n"
    result = discover(SITE, served(body.encode()))
    assert result.blocked is False
    assert not result.robots.is_allowed(f"{SITE}/access%20denied")


@pytest.mark.parametrize("start", [1495, 1600], ids=["line-cut-in-two", "line-after-the-part"])
def test_a_long_comment_header_is_left_out(start):
    """The first ``User-agent`` line starts at *start*, at or past the checked part."""
    header = "# 403 forbidden pages\n"
    header += "#" * (start - len(header) - 1) + "\n"
    result = discover(SITE, served((header + RULES).encode()))
    assert result.blocked is False
    assert not result.robots.is_allowed(f"{SITE}/private")


def test_a_block_page_with_a_line_like_a_rule_is_still_found():
    body = b"Allow: GET, HEAD\nError #1020: access denied\n"
    assert discover(SITE, served(body)).blocked is True


@pytest.mark.xfail(reason="sitemapper#30", strict=True)
def test_a_block_page_that_names_the_user_agent_is_still_found():
    body = b"Error #1020: access denied\nUser-agent: Mozilla/5.0\n"
    assert discover(SITE, served(body)).blocked is True


@pytest.mark.parametrize("encoding", ["utf-8", "ISO-8859-1"])
def test_a_bom_does_not_hide_the_first_group(encoding):
    """``requests`` reads a text reply without a charset as ISO-8859-1."""
    result = discover(SITE, served(codecs.BOM_UTF8 + RULES.encode(), encoding))
    assert [g.user_agents for g in result.robots.groups] == [["*"]]
    assert not result.robots.is_allowed(f"{SITE}/private")
    assert result.robots.raw_text == RULES
