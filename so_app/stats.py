"""Statistics shared by every axis. No Streamlit here."""

from __future__ import annotations

import math


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% confidence interval of a share k/n (Wilson method, valid for small n and shares near 0 or 1).

    Returns (nan, nan) when n is 0. The bounds are kept between 0 and 1.
    """
    if n == 0:
        return math.nan, math.nan
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return max(0.0, float(centre - half)), min(1.0, float(centre + half))


def intervals_overlap(a: tuple[float, float], b: tuple[float, float]) -> bool:
    """True when two intervals (low, high) overlap. Used to state a gap only when it is clear."""
    return not (a[0] > b[1] or b[0] > a[1])
