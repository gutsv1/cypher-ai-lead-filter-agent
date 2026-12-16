"""Apollo search URL build/parse. ASCII-only.

Apollo uses SPA hash routing: the search query lives after '#/people?'. The
split here treats everything before '?' as base and everything after as the
query, which handles both '#/people?page=1&...' and '/people?page=1&...'.

Cypher NEVER invents an Apollo industry tag ID — it only manipulates values
the AM already supplied by pasting the UI-generated URL back.
"""
from __future__ import annotations
from urllib.parse import parse_qsl, urlencode
from .roundtrip import assert_ascii


def parse(url: str):
    """Return (base, params) where params is a list of (key, value) tuples."""
    base, _, query = url.partition("?")
    return base, parse_qsl(query, keep_blank_values=True)


def encode(params) -> str:
    """Encode a list of (key, value) tuples (or dict) into a query string."""
    assert_ascii(urlencode(params))
    return urlencode(params)


def build(base: str, params) -> str:
    assert_ascii(base)
    # Reject non-ASCII in keys/values BEFORE urlencode silently percent-encodes
    # them — a smart quote in a title is a data smell, not something to bury.
    for k, v in params:
        assert_ascii(str(k))
        assert_ascii(str(v))
    qs = urlencode(params)
    assert_ascii(qs)
    return base + ("?" + qs if qs else "")


def set_param(url: str, key: str, value) -> str:
    """Set/replace a single param in place, preserving order and other params."""
    base, params = parse(url)
    out, replaced = [], False
    for k, v in params:
        if k == key:
            out.append((k, str(value)))
            replaced = True
        else:
            out.append((k, v))
    if not replaced:
        out.append((key, str(value)))
    return build(base, out)


def set_page(url: str, page: int) -> str:
    return set_param(url, "page", page)
