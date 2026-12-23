"""Transport layer for sitemapper.

All HTTP is routed through :class:`unblock_requests.CloudflareSession` so
recon works on Cloudflare-fronted sites.  The session reads its configuration
from the ``SITEMAPPER_*`` env namespace:

    SITEMAPPER_FLARESOLVERR_URL       FlareSolverr base URL (e.g. http://localhost:8191)
    SITEMAPPER_FLARESOLVERR_FALLBACK  ``1`` to escalate blocked GETs to the solver
    SITEMAPPER_TRANSPORT              force a mode (requests/curl_cffi/wayback/flaresolverr)
    SITEMAPPER_WAYBACK_FALLBACK       ``1`` to fall back to the Wayback Machine on failure
"""
from __future__ import annotations

import html
import os
import re
from typing import Optional
from xml.etree import ElementTree as ET

from unblock_requests import CloudflareSession

_ENV_PREFIX = "SITEMAPPER"

# how the browser of a solver shows a text file, and where its XML viewer keeps an XML file
_TEXT_VIEW = re.compile(rb'\A\s*<html><head>(?:<meta[^<>]*>)*</head><body>'
                        rb'<pre style="word-wrap[^<>"]*">(.*)</pre></body></html>\s*\Z', re.DOTALL)
_XML_VIEWER = "webkit-xml-viewer-source-xml"
_XML_DECLARATION = re.compile(r"\A\s*<\?xml\s+version[^>]*\?>")


def file_of_reply(data: bytes) -> bytes:
    """The text or XML file of a reply. A browser wraps such a file in a page of
    its own; every other reply is returned as it is."""
    shown = _TEXT_VIEW.match(data)
    if shown:
        text = html.unescape(shown[1].decode("utf-8", "replace"))
        # the browser has decoded the file, so the encoding that it declares is past
        return _XML_DECLARATION.sub("", text).encode()
    if _XML_VIEWER.encode() in data:
        try:
            source = ET.fromstring(data).find(f".//*[@id='{_XML_VIEWER}']")
        except ET.ParseError:
            return data
        if source is not None and len(source):
            return ET.tostring(source[0])
    return data


def make_session(
    *,
    flaresolverr_url: Optional[str] = None,
    flaresolverr_fallback: Optional[bool] = None,
    wayback_fallback: Optional[bool] = None,
    timeout: float = 30.0,
) -> CloudflareSession:
    """Return a :class:`~unblock_requests.CloudflareSession` configured for
    sitemapper recon.

    Args:
        flaresolverr_url:      FlareSolverr base URL.  Overrides the env var
                               ``SITEMAPPER_FLARESOLVERR_URL``.
        flaresolverr_fallback: Escalate blocked GETs to FlareSolverr; keep
                               the fast curl-cffi path for normal requests.
                               ``None`` (default) reads
                               ``SITEMAPPER_FLARESOLVERR_FALLBACK``.
        wayback_fallback:      Fall back to the Wayback Machine when the live
                               request fails completely.  ``None`` (default)
                               reads ``SITEMAPPER_WAYBACK_FALLBACK``.
        timeout:               Default socket timeout in seconds (unused by
                               the session itself but stored for callers).

    Returns:
        A ready-to-use :class:`~unblock_requests.CloudflareSession`.
    """
    fs_url = flaresolverr_url or os.environ.get(f"{_ENV_PREFIX}_FLARESOLVERR_URL")
    s = CloudflareSession(
        flaresolverr_url=fs_url,
        flaresolverr_fallback=flaresolverr_fallback,
        wayback_fallback=wayback_fallback,
        env_prefix=_ENV_PREFIX,
    )
    return s
