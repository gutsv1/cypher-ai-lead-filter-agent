"""ZoomInfo search URL handling: criteria live in a base64-encoded JSON blob.

The 'page' field lives INSIDE the blob — decode, patch, re-encode.

FORMAT CONFIRMED against a real zi-lite search URL (2026-01):
- host:       https://zi-lite.zoominfo.com/#/search/people
- blob param: `query`
- encoding:   URL-safe base64, WITH `=` padding (urlencoded as %3D in the URL)
- payload:    flat JSON, camelCase keys (see CONFIRMED_KEYS below)
- `page` is a top-level int; patch it in place.
"""
from __future__ import annotations
import base64
import json
from urllib.parse import parse_qsl, urlencode
from .roundtrip import assert_ascii

DEFAULT_BLOB_PARAM = "query"  # CONFIRMED

# CONFIRMED keys from a real zi-lite.zoominfo.com people-search URL.
CONFIRMED_KEYS = [
    "page", "companyPastOrPresent", "isCertified", "sortBy", "sortOrder",
    "excludeDefunctCompanies", "confidenceScoreMin", "confidenceScoreMax",
    "outputCurrencyCode", "inputCurrencyCode", "excludeNoCompany",
    "returnOnlyBoardMembers", "excludeBoardMembers", "fetchLeadIndicator",
    "fetchLeadStatus", "hasEmail", "includeZiGTM", "totalPriority",
    "timestamp", "titleSeniority", "doziIndustry", "personTitle", "country",
    "employeeSizeMin", "employeeSizeMax", "revenueMinIn000s",
    "revenueMaxIn000s",
]

# The 22 PARENT doziIndustry slugs (complete set, confirmed). Sub-slugs use
# dot-notation (`parent.sub`) and are documented in lib/zoominfo-slugs.md —
# that table is the single source of truth; do not duplicate it here.
CONFIRMED_DOZI_INDUSTRY = [
    "agriculture", "bizservice", "conglomerate", "construction",
    "consumerservices", "education", "energy", "finance", "government",
    "healthservices", "hospitality", "hospitals", "insurance", "legal",
    "media", "mfg", "mm", "orgs", "realestate", "retail", "software",
    "telecom", "transportation",
]


class BlobDecodeError(ValueError):
    """Raised when the base64 blob cannot be decoded/parsed."""


def decode_blob(blob: str):
    """base64 -> JSON object. Tolerates missing padding and url-safe chars."""
    padded = blob + "=" * (-len(blob) % 4)
    try:
        raw = base64.urlsafe_b64decode(padded.encode("utf-8"))
    except Exception as exc:  # noqa: BLE001 — re-raise as BlobDecodeError
        raise BlobDecodeError(f"base64 decode failed: {exc}") from exc
    try:
        return json.loads(raw.decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise BlobDecodeError(f"blob JSON parse failed: {exc}") from exc


def encode_blob(obj) -> str:
    raw = json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    # Keep `=` padding — that is what zi-lite itself emits (as %3D in the URL).
    return base64.urlsafe_b64encode(raw).decode("ascii")


def parse(url: str, blob_param: str = DEFAULT_BLOB_PARAM):
    """Return (base, params) with the blob param value decoded in place.

    The decoded blob is stored under the same param key as a dict so
    roundtrip() can compare structurally.
    """
    base, _, query = url.partition("?")
    params = parse_qsl(query, keep_blank_values=True)
    out = []
    for k, v in params:
        if k == blob_param and v:
            out.append((k, decode_blob(v)))
        else:
            out.append((k, v))
    return base, out


def encode(params) -> str:
    out = []
    for k, v in params:
        if isinstance(v, dict):
            out.append((k, encode_blob(v)))
        else:
            out.append((k, v))
    return urlencode(out)


def build(base: str, params) -> str:
    assert_ascii(base)
    return base + "?" + encode(params)


def set_page(url: str, page: int, blob_param: str = DEFAULT_BLOB_PARAM) -> str:
    base, params = parse(url, blob_param)
    out = []
    for k, v in params:
        if k == blob_param and isinstance(v, dict):
            v["page"] = page
            out.append((k, v))
        else:
            out.append((k, v))
    return build(base, out)
