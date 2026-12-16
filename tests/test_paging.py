import pytest

from lib import paging


def test_total_pages_ceiling():
    assert paging.total_pages(0) == 1
    assert paging.total_pages(1) == 1
    assert paging.total_pages(25) == 1
    assert paging.total_pages(26) == 2


def test_sample_pages_within_ceiling_no_clamp():
    # 1,200 rows -> 48 pages -> samples {1, round(19.2)=19, round(40.8)=41}
    pages, clamped = paging.sample_pages(1200)
    assert clamped is False
    assert pages == [1, 19, 41]


def test_sample_pages_over_ceiling_clamps():
    # 9,500 rows -> 380 pages -> UI ceiling clamps to {1, 50, 100} + flag
    pages, clamped = paging.sample_pages(9500)
    assert clamped is True
    assert pages == [1, 50, 100]


def test_page_index_never_exceeds_100():
    for count in (2501, 5000, 99999):
        pages, clamped = paging.sample_pages(count)
        assert clamped is True
        assert max(pages) <= paging.MAX_RENDERABLE_PAGE


def test_negative_count_rejected():
    with pytest.raises(ValueError):
        paging.total_pages(-1)


def test_build_page_links_uses_setter():
    def set_page(url, page):
        return f"{url}&page={page}"
    links = paging.build_page_links("https://x/y", set_page, 1200)
    assert links == [
        (1, "https://x/y&page=1"),
        (19, "https://x/y&page=19"),
        (41, "https://x/y&page=41"),
    ]
