import pytest

from lib import zoominfo_blob, roundtrip


# Real zi-lite.zoominfo.com URL structure (confirmed 2026-01).
REAL_URL = (
    "https://zi-lite.zoominfo.com/#/search/people?query="
    "eyJwYWdlIjoxLCJjb3VudHJ5IjoiQ2FuYWRhLFVuaXRlZCBTdGF0ZXMiLCJlbXBsb3llZVNpemVNaW4iOjgs"
    "ImVtcGxveWVlU2l6ZU1heCI6MjAwLCJkb3ppSW5kdXN0cnkiOiJzb2Z0d2FyZSxmaW5hbmNlIn0%3D%3D"
)


def _sample_url():
    blob = zoominfo_blob.encode_blob(
        {"doziIndustry": "software,finance", "employeeSizeMin": 8, "page": 1}
    )
    return f"https://zi-lite.zoominfo.com/#/search/people?query={blob}"


def test_blob_param_is_query():
    base, params = zoominfo_blob.parse(_sample_url())
    assert base == "https://zi-lite.zoominfo.com/#/search/people"
    k, v = params[0]
    assert k == "query"
    assert isinstance(v, dict)  # blob decoded in place


def test_blob_roundtrip():
    obj = {"a": 1, "b": [1, 2, 3], "s": "héllo"}  # non-ascii value
    assert zoominfo_blob.decode_blob(zoominfo_blob.encode_blob(obj)) == obj


def test_encode_keeps_padding():
    # zi-lite emits `=` padding; confirm we match that, not strip it
    blob = zoominfo_blob.encode_blob({"page": 1})
    # base64 of a small odd-length payload will end in '=' padding
    assert "=" in blob or len(blob) % 4 == 0


def test_set_page_patches_inside_blob():
    out = zoominfo_blob.set_page(_sample_url(), 77)
    _, params = zoominfo_blob.parse(out)
    blob = dict(params)["query"]
    assert blob["page"] == 77
    # sibling keys survive
    assert blob["doziIndustry"] == "software,finance"
    assert blob["employeeSizeMin"] == 8


def test_set_page_on_real_url_structure():
    # page inside the blob is 1 -> must become 90, everything else intact
    out = zoominfo_blob.set_page(REAL_URL, 90)
    _, params = zoominfo_blob.parse(out)
    blob = dict(params)["query"]
    assert blob["page"] == 90
    assert blob["country"] == "Canada,United States"
    assert blob["doziIndustry"] == "software,finance"


def test_roundtrip_zoominfo_url():
    roundtrip.roundtrip(zoominfo_blob, _sample_url())


def test_roundtrip_real_url():
    roundtrip.roundtrip(zoominfo_blob, REAL_URL)


def test_bad_blob_raises():
    with pytest.raises(zoominfo_blob.BlobDecodeError):
        zoominfo_blob.decode_blob("!!!not-base64!!!")


def test_unpadded_blob_decodes():
    obj = {"x": 1}
    blob = zoominfo_blob.encode_blob(obj).rstrip("=")
    assert zoominfo_blob.decode_blob(blob) == obj


def test_confirmed_dozi_slugs_present():
    # parent slugs only — subs (e.g. hospitality.lodging) live in zoominfo-slugs.md.
    # 23 parents: hospitality AND hospitals are two distinct parents (seed's "22"
    # header is an off-by-one; it lists 23 names, matching the real URL).
    assert "hospitality" in zoominfo_blob.CONFIRMED_DOZI_INDUSTRY
    assert "hospitals" in zoominfo_blob.CONFIRMED_DOZI_INDUSTRY
    assert "software" in zoominfo_blob.CONFIRMED_DOZI_INDUSTRY
    assert len(zoominfo_blob.CONFIRMED_DOZI_INDUSTRY) == 23
