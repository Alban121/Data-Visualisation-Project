"""Populations compared in the app and how they are described under every figure.

The country lists implement decision 0004 (France vs Western Europe). Changing them changes
every figure of the app and requires a new decision.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

FRANCE = "France"
WESTERN_EUROPE = "Western Europe"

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
MIN_N = 30

VOLUNTEER_NOTE = (
    "Respondents are volunteers of an online survey (Stack Overflow Developer Survey). "
    "Every share is a share of respondents, not of all developers."
)

# Organisation size in four groups, the same for every axis (OrgSize has 8 published answers).
ORG_SIZE_GROUPS = {
    "Just me - I am a freelancer, sole proprietor, etc.": "Freelancer (just me)",
    "Less than 20 employees": "Fewer than 100 employees",
    "20 to 99 employees": "Fewer than 100 employees",
    "100 to 499 employees": "100 to 999 employees",
    "500 to 999 employees": "100 to 999 employees",
    "1,000 to 4,999 employees": "1,000 employees or more",
    "5,000 to 9,999 employees": "1,000 employees or more",
    "10,000 or more employees": "1,000 employees or more",
}
ORG_SIZE_ORDER = ["Freelancer (just me)", "Fewer than 100 employees", "100 to 999 employees",
                  "1,000 employees or more"]

EXPERIENCE_BINS = [-0.1, 2, 5, 10, 20, float("inf")]
EXPERIENCE_LABELS = ["0-2 years", "3-5 years", "6-10 years", "11-20 years", "21 years or more"]


def add_zone(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df with a `Zone` column: France, Western Europe, or NaN (other countries)."""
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


def filter_by_selections(df: pd.DataFrame, selections: dict[str, list[str]]) -> pd.DataFrame:
    """Keep respondents matching every non-empty selection.

    `selections` maps a column to the accepted values. An empty list means "everyone": respondents
    whose value is unknown are then kept too.
    """
    mask = pd.Series(True, index=df.index)
    for column, values in selections.items():
        if values:
            mask &= df[column].isin(values)
    return df[mask]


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
        text = f"Population: {self.who}, {self.year} survey, n = {self.n:,} respondents"
        if not is_reliable(self.n):
            text += f" (fewer than {MIN_N} respondents: fragile figure)"
        return text + "."
