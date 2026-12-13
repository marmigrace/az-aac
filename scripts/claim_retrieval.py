"""Fetch public documentation for the explicit claim check only."""

from contextlib import closing
from functools import lru_cache
from http.client import HTTPException, HTTPSConnection
from urllib.parse import urljoin, urlsplit

# Upper bound from source_domains. A register edit cannot expand network access.
SOURCE_HOSTS = frozenset({
    "azure.github.io",
    "azure.microsoft.com",
    "developer.hashicorp.com",
    "docs.github.com",
    "learn.microsoft.com",
    "registry.terraform.io",
})
MAX_BYTES = 2_000_000
MAX_REDIRECTS = 5


class UnsupportedSource(ValueError):
    """The source destination or response format is unsupported."""


def _check_characters(url):
    """Reject controls and whitespace before the parser can strip them."""
    if (not isinstance(url, str) or not url.isascii() or not url.isprintable()
            or " " in url or "\\" in url):
        raise UnsupportedSource("invalid source URL")


def validate_url(url):
    """Check the complete authority, excluding credentials, ports and lookalikes."""
    _check_characters(url)
    try:
        parts = urlsplit(url)
    except ValueError as exc:
        raise UnsupportedSource("invalid source URL") from exc
    if parts.scheme != "https" or parts.netloc.lower() not in SOURCE_HOSTS:
        raise UnsupportedSource("unsupported source destination")


def _read_html(reply):
    if reply.status != 200:
        return None
    if reply.headers.get_content_type() != "text/html":
        raise UnsupportedSource("unsupported source format")
    body = reply.read(MAX_BYTES + 1)
    length = reply.headers.get("Content-Length")
    if length is not None and length.strip() != str(len(body)):
        return None
    if len(body) > MAX_BYTES or not body.strip():
        return None
    return body.decode("utf-8")


@lru_cache(maxsize=64)
def download(url):
    """Return HTML or None on read failure. Validate each hop before connecting."""
    for _ in range(MAX_REDIRECTS + 1):
        validate_url(url)
        parts = urlsplit(url)
        target = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
        try:
            with closing(HTTPSConnection(parts.hostname, timeout=15)) as connection:
                connection.request("GET", target, headers={"User-Agent": "docs-check"})
                with closing(connection.getresponse()) as reply:
                    if reply.status not in (301, 302, 303, 307, 308):
                        return _read_html(reply)
                    location = reply.headers.get("Location")
                    if not location:
                        return None
                    _check_characters(location)
                    try:
                        url = urljoin(url, location)
                    except ValueError as exc:
                        raise UnsupportedSource("invalid redirect URL") from exc
        except (HTTPException, OSError, UnicodeError):
            return None
    return None
