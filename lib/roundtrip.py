"""URL round-trip validation: every generated URL must decode back to itself.

ASCII-only enforcement lives here (curly quotes / smart dashes corrupt a search
silently). Codec contract used throughout the lib:

    codec.parse(url)            -> (base, params)   # params: list of (k, v)
    codec.build(base, params)   -> url
"""
from __future__ import annotations
import unicodedata


class NonAsciiUrl(ValueError):
    """Raised when a URL component contains a non-ASCII character."""


class RoundTripError(ValueError):
    """Raised when a URL does not survive a parse/re-encode round-trip."""


def assert_ascii(text: str) -> str:
    for i, ch in enumerate(text):
        if ord(ch) > 127:
            name = unicodedata.name(ch, "?")
            raise NonAsciiUrl(
                f"non-ASCII char {ch!r} ({name}) at position {i}"
            )
    return text


def roundtrip(codec, url: str) -> None:
    """parse -> build -> parse; the canonical params must match."""
    base, params = codec.parse(url)
    reencoded = codec.build(base, params)
    _, second = codec.parse(reencoded)
    if params != second:
        raise RoundTripError("URL does not survive a round-trip")
