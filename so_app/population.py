"""Populations compared in the app and how they are described under every figure.

The country lists implement decision 0004 (France vs Western Europe). Changing them changes
every figure of the app and requires a new decision.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

FRANCE = "France"
WESTERN_EUROPE = "Europe de l'Ouest"

# Exact labels of the `Country` column (decision 0004). France is excluded from Western Europe.
WESTERN_EUROPE_COUNTRIES = (
    "Germany",
    "Netherlands",
    "Belgium",
    "United Kingdom of Great Britain and Northern Ireland",
    "Spain",
    "Italy",
    "Switzerland",
    "Austria",
    "Ireland",
    "Portugal",
    "Luxembourg",
)

ZONES = (FRANCE, WESTERN_EUROPE)

# Minimum number of respondents behind a share before the app shows it as reliable.
# Proposed in decision 0008 (remark R3); not yet accepted by the group.
MIN_N = 30

VOLUNTEER_NOTE = (
    "Les répondants sont des volontaires d'une enquête en ligne (Stack Overflow Developer Survey). "
    "Chaque part est une part des répondants, pas de l'ensemble des développeurs."
)

EXPERIENCE_BINS = [-0.1, 2, 5, 10, 20, float("inf")]
EXPERIENCE_LABELS = ["0-2 ans", "3-5 ans", "6-10 ans", "11-20 ans", "21 ans et plus"]


def add_zone(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df with a `Zone` column: France, Europe de l'Ouest, or NaN (other countries)."""
    out = df.copy()
    zone = pd.Series(pd.NA, index=out.index, dtype="object")
    zone[out["Country"] == "France"] = FRANCE
    zone[out["Country"].isin(WESTERN_EUROPE_COUNTRIES)] = WESTERN_EUROPE
    out["Zone"] = zone
    return out


def keep_zones(df: pd.DataFrame) -> pd.DataFrame:
    """Respondents of France and Western Europe only, with the `Zone` column."""
    out = add_zone(df)
    return out[out["Zone"].notna()].copy()


def add_experience_band(df: pd.DataFrame, column: str = "WorkExp") -> pd.DataFrame:
    """Return a copy of df with `ExperienceBand`, professional experience grouped in five bands."""
    out = df.copy()
    years = pd.to_numeric(out[column], errors="coerce")
    out["ExperienceBand"] = pd.cut(years, EXPERIENCE_BINS, labels=EXPERIENCE_LABELS)
    return out


def is_reliable(n: int, min_n: int = MIN_N) -> bool:
    """True when a share rests on enough respondents to be shown without a warning."""
    return n >= min_n


@dataclass(frozen=True)
class Population:
    """Who is behind a figure: which respondents, which year, how many."""

    who: str
    year: int
    n: int

    def caption(self) -> str:
        n_text = f"{self.n:,}".replace(",", " ")  # French thousands separator: 3 400
        text = f"Population : {self.who}, enquête {self.year}, n = {n_text} répondants"
        if not is_reliable(self.n):
            text += f" (moins de {MIN_N} répondants : chiffre fragile)"
        return text + "."
