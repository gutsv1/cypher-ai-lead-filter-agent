import pytest

from lib import split_advisor


def _search():
    return {
        "id": "S1",
        "tool": "apollo",
        "vertical": "dental",
        "geo": ["US", "CA", "UK"],
        "headcount": ["8-15", "16-30"],
        "sub_industry": ["orthodontics", "endodontics"],
        "count": 18500,
    }


def test_advise_picks_sub_industry_first():
    assert split_advisor.advise(_search()) == "sub_industry"


def test_advise_skips_already_split_dimensions():
    s = _search()
    s["split_history"] = ["sub_industry"]
    assert split_advisor.advise(s) == "headcount"


def test_advise_none_when_under_cap():
    s = _search()
    s["count"] = 9000
    assert split_advisor.advise(s) is None


def test_split_preserves_invariant():
    parent = _search()
    children = split_advisor.split(parent, "geo")
    assert len(children) == 3
    split_advisor.assert_invariant(parent, children, "geo")


def test_split_invariant_violation_detected():
    parent = _search()
    children = split_advisor.split(parent, "geo")
    children[0]["headcount"] = ["1-7"]  # sabotage a non-split field
    with pytest.raises(split_advisor.SplitInvariantViolation):
        split_advisor.assert_invariant(parent, children, "geo")


def test_split_records_history():
    parent = _search()
    child = split_advisor.split(parent, "headcount")[0]
    assert child["split_history"] == ["headcount"]
    assert child["_split_from"] == "S1"
    assert child["count"] is None


def test_cannot_split_single_unit():
    s = _search()
    s["vertical"] = ["dental"]  # only one unit
    with pytest.raises(ValueError):
        split_advisor.split(s, "vertical")
