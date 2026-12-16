import pytest

from lib import capcheck


def test_under_cap_passes():
    capcheck.check(9999)
    capcheck.check(10000)


def test_over_cap_hard_fails():
    with pytest.raises(capcheck.CapExceeded):
        capcheck.check(10001)


def test_is_over():
    assert capcheck.is_over(10001) is True
    assert capcheck.is_over(10000) is False


def test_marginal_overage():
    # 10000 + 5% = 500 -> 10499 is marginal, 10501 is not
    assert capcheck.overage_is_marginal(10499) is True
    assert capcheck.overage_is_marginal(10501) is False
    assert capcheck.overage_is_marginal(9999) is False  # not over at all
