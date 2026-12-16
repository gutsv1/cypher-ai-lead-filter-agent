import pytest

from lib import bands


def test_parse_band():
    assert bands.parse_band("8-15") == (8, 15)
    assert bands.parse_band("50+") == (50, None)
    assert bands.parse_band("20") == (20, 20)


def test_overlap_at_boundary_rejected():
    # 8-15 vs 15-30 share boundary 15 -> overlap
    assert bands.overlaps((8, 15), (15, 30)) is True


def test_disjoint_bands_ok():
    assert bands.overlaps((8, 14), (15, 30)) is False


def test_validate_no_overlap_raises_with_names():
    with pytest.raises(bands.BandOverlap) as exc:
        bands.validate_no_overlap(["8-15", "15-30", "31-50"])
    assert "8-15" in str(exc.value) and "15-30" in str(exc.value)


def test_validate_no_overlap_passes_on_clean_bands():
    bands.validate_no_overlap(["8-14", "15-30", "31-50"])  # no raise


def test_open_band_overlaps_above():
    assert bands.overlaps((50, None), (40, 60)) is True
