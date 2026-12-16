"""Split order + invariant enforcement. Least damaging first.

Split order: sub-industry -> headcount band -> geography -> vertical.
Every field other than the split dimension stays byte-identical.
"""
from __future__ import annotations

SPLIT_ORDER = ["sub_industry", "headcount", "geo", "vertical"]

# fields that legitimately change or are per-child metadata during a split
_SPLIT_META = {
    "id", "count", "status", "url",
    "_split_from", "_split_on", "split_history",
}


class SplitInvariantViolation(ValueError):
    """Raised when a non-split field changes during a split."""


def _splittable(search: dict, dim: str) -> bool:
    units = search.get(dim)
    return isinstance(units, (list, tuple)) and len(units) >= 2


def advise(search: dict, cap: int = 10000) -> str:
    """Return the next split dimension for an over-cap search, or None."""
    count = search.get("count")
    if count is None:
        raise ValueError("search missing count")
    if count <= cap:
        return None
    for dim in SPLIT_ORDER:
        if dim in (search.get("split_history") or []):
            continue
        if _splittable(search, dim):
            return dim
    return None


def split(search: dict, dimension: str) -> list:
    """Split a search on `dimension`, one child per unit. Invariants preserved."""
    units = search.get(dimension)
    if not _splittable(search, dimension):
        raise ValueError(
            f"cannot split {dimension}: need >=2 units, got {units!r}"
        )
    children = []
    for unit in units:
        child = dict(search)
        child[dimension] = [unit]
        child["_split_from"] = search.get("id")
        child["_split_on"] = dimension
        child["count"] = None  # unknown until the AM reports it
        child["split_history"] = (search.get("split_history") or []) + [dimension]
        children.append(child)
    return children


def assert_invariant(parent: dict, children: list, dimension: str) -> None:
    for child in children:
        for k, v in parent.items():
            if k == dimension or k in _SPLIT_META:
                continue
            if child.get(k) != v:
                raise SplitInvariantViolation(
                    f"field {k} changed during split on {dimension}: "
                    f"{v!r} -> {child.get(k)!r}"
                )
