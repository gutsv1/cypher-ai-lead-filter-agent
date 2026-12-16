"""Export-cap enforcement. 10,000 universal. A check, not a guideline."""
from __future__ import annotations

UNIVERSAL_CAP = 10000
MARGINAL_RATIO = 0.05  # overage within 5% of cap counts as "marginal"


class CapExceeded(ValueError):
    """Raised when a search count exceeds the export cap."""


def is_over(count: int, cap: int = UNIVERSAL_CAP) -> bool:
    return count > cap


def check(count: int, cap: int = UNIVERSAL_CAP) -> None:
    """Hard-fail on over-cap; never passes silently."""
    if count > cap:
        raise CapExceeded(
            f"count {count} exceeds export cap {cap}; must split before use"
        )


def overage_is_marginal(count: int, cap: int = UNIVERSAL_CAP,
                        ratio: float = MARGINAL_RATIO) -> bool:
    """True when an overage is small enough to flag rather than split unasked."""
    if count <= cap:
        return False
    return (count - cap) <= (cap * ratio)
