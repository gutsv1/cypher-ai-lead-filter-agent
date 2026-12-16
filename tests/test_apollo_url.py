import pytest

from lib import apollo_url, roundtrip


URL = "https://app.apollo.io/#/people?page=1&sortAscending=false&industryTagIds[]=5567cb927365645a5d000000&personTitles[]=Founder"


def test_parse_splits_base_and_params():
    base, params = apollo_url.parse(URL)
    assert base == "https://app.apollo.io/#/people"
    assert ("page", "1") in params
    assert ("industryTagIds[]", "5567cb927365645a5d000000") in params


def test_set_page_replaces_in_place():
    out = apollo_url.set_page(URL, 90)
    base, params = apollo_url.parse(out)
    assert dict(params)["page"] == "90"
    # page appears once
    assert sum(1 for k, _ in params if k == "page") == 1


def test_set_param_preserves_other_params():
    out = apollo_url.set_param(URL, "page", "5")
    _, params = apollo_url.parse(out)
    assert ("industryTagIds[]", "5567cb927365645a5d000000") in params
    assert ("personTitles[]", "Founder") in params


def test_roundtrip_apollo_url():
    roundtrip.roundtrip(apollo_url, URL)


def test_curly_quote_rejected_with_offender_named():
    with pytest.raises(roundtrip.NonAsciiUrl) as exc:
        apollo_url.set_param(URL, "personTitles[]", "Founder\u2019s Office")
    assert "\u2019" in str(exc.value)


def test_smart_dash_rejected():
    base, params = apollo_url.parse(URL)
    params.append(("q", "health\u2013care"))
    with pytest.raises(roundtrip.NonAsciiUrl):
        apollo_url.build(base, params)


def test_non_ascii_in_base_rejected():
    with pytest.raises(roundtrip.NonAsciiUrl):
        apollo_url.build("https://app.apollo.io/#/p\u00e9ople", [])
