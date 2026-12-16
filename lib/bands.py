"""Headcount band parsing + overlap validation (boundary-inclusive)."""
from __future__ import annotations

OPEN = float("inf")


class BandOverlap(ValueError):
    """Raised when two headcount bands overlap at a shared boundary."""


def parse_band(text):
    """Parse '8-15' -> (8, 15); '50+' -> (50, None); '20' -> (20, 20)."""
    t = str(text).strip()
    if t.endswith("+"):
        return (int(t[:-1]), None)
    if "-" in t:
        lo, hi = t.split("-", 1)
        lo, hi = int(lo.strip()), int(hi.strip())
        if hi < lo:
            raise ValueError(f"band {text!r} has hi < lo")
        return (lo, hi)
    return (int(t), int(t))


def _hi(band):
    return OPEN if band[1] is None else band[1]


def overlaps(a, b) -> bool:
    """Boundary-inclusive: 8-15 vs 15-30 DOES overlap at 15."""
    return a[0] <= _hi(b) and b[0] <= _hi(a)


def validate_no_overlap(bands) -> None:
    """Raise BandOverlap naming the first offending pair, or return None."""
    parsed = [(parse_band(b) if isinstance(b, str) else b, b) for b in bands]
    for i in range(len(parsed)):
        for j in range(i + 1, len(parsed)):
            a, al = parsed[i]
            b, bl = parsed[j]
            if overlaps(a, b):
                raise BandOverlap(f"bands {al} and {bl} overlap at the boundary")
