"""Shared look of the figures: colours and number format. No Streamlit here.

One colour carries the message (France, or the highlighted solution); greys carry the context.
An axis may choose another highlight colour, but keeps the greys and the number format.
"""

from __future__ import annotations

import pandas as pd

HIGHLIGHT = "#D9480F"  # the message: France, or the highlighted solution
CONTEXT = "#BDBDBD"  # everything else
CONTEXT_DARK = "#6E6E6E"  # Western Europe when compared with France
TEXT = "#333333"
SOURCE = "Source : Stack Overflow Developer Survey 2026."


def pct(x: float, digits: int = 0) -> str:
    """French percentage with a narrow no-break space: 12 %, 12,3 %. Missing values give –."""
    if pd.isna(x):
        return "–"
    return f"{x * 100:.{digits}f}".replace(".", ",") + " %"


def ratio(x: float, digits: int = 1) -> str:
    """French ratio: 2,5. Missing values give –."""
    if pd.isna(x):
        return "–"
    return f"{x:.{digits}f}".replace(".", ",")
