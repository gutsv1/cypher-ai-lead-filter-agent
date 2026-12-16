"""Page-depth math for Apollo / ZoomInfo search result lists.

Both tools render at most 100 pages in the UI. At 25 rows/page that is a
2,500-row visibility window. Deep-page sampling therefore clamps to page 100
and flags anything beyond as unverifiable in-UI rather than claiming a
deep-page check that was never performed.
"""
from __future__ import annotations

ROWS_PER_PAGE = 25
MAX_RENDERABLE_PAGE = 100  # Apollo and ZoomInfo UI ceiling


def total_pages(count: int, per_page: int = ROWS_PER_PAGE) -> int:
    if count < 0:
        raise ValueError("count must be >= 0")
    if per_page < 1:
        raise ValueError("per_page must be >= 1")
    return max(1, -(-count // per_page))  # ceiling division, min 1


def sample_pages(count: int, per_page: int = ROWS_PER_PAGE):
    """Return (pages, clamped).

    pages   — sorted list of 1-3 page indices to sample.
    clamped — True when capped by the 100-page ceiling (pages beyond 100 are
              not renderable in either tool's UI and are therefore unverified).
    """
    pages = total_pages(count, per_page)
    if pages <= MAX_RENDERABLE_PAGE:
        idxs = {1, max(1, round(pages * 0.40)), max(1, round(pages * 0.85))}
        return sorted(idxs), False
    return [1, 50, 100], True


def build_page_links(url: str, set_page, count: int) -> list:
    """Build up to 3 clickable (page, url) links for a search.

    set_page is a tool-specific callable url, page -> url (apollo_url.set_page
    or zoominfo_blob.set_page). Returns list of (page_index, url) tuples.
    """
    pages, _ = sample_pages(count)
    return [(p, set_page(url, p)) for p in pages]
