"""Usage of selected Microsoft ecosystem tools and other open-source technologies."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

import pandas as pd

from so_app.multiselect import split_options
from so_app.population import ZONES


@dataclass(frozen=True)
class Family:
    columns: dict[int, str]
    microsoft: str
    open_source: tuple[str, ...]

    @property
    def options(self) -> tuple[str, ...]:
        return (self.microsoft, *self.open_source)


FAMILIES = {
    "Bases de données": Family(
        {2025: "DatabaseHaveWorkedWith", 2026: "DatabasesHaveWorkedWith"},
        "Microsoft SQL Server", ("PostgreSQL", "MariaDB"),
    ),
    "Langages": Family(
        {2025: "LanguageHaveWorkedWith", 2026: "LanguagesHaveWorkedWith"},
        "C#", ("Python", "PHP"),
    ),
    "Technologies web": Family(
        {2025: "WebframeHaveWorkedWith", 2026: "WebFrameworkHaveWorkedWith"},
        "ASP.NET Core", ("Django", "FastAPI", "Laravel"),
    ),
}


def survey_columns(year: int) -> tuple[str, ...]:
    return tuple(family.columns[year] for family in FAMILIES.values())


def filter_experience(survey: pd.DataFrame, bands: list[str]) -> pd.DataFrame:
    """Keep every respondent when the professional experience filter is empty."""
    return survey[survey["ExperienceBand"].isin(bands)] if bands else survey


def _answered_by_zone(survey: pd.DataFrame, column: str) -> Iterator[tuple[str, pd.Series]]:
    for zone in ZONES:
        answers = survey.loc[survey["Zone"].eq(zone), column].dropna().astype("string")
        answers = answers[answers.str.strip().ne("")].reset_index(drop=True)
        yield zone, answers


def _summarize(counts: dict[str, int], zone: str, year: int, n: int) -> pd.DataFrame:
    table = pd.DataFrame({"option": list(counts), "n_selecting": list(counts.values())})
    return table.assign(Zone=zone, year=year, n_answered=n, share=table["n_selecting"] / n)


def usage_shares(survey: pd.DataFrame, family: Family, year: int) -> pd.DataFrame:
    """Count each respondent at most once per option in the selected family."""
    frames = []
    for zone, answers in _answered_by_zone(survey, family.columns[year]):
        selected = split_options(answers)
        counts = {option: selected[selected.eq(option)].index.nunique() for option in family.options}
        frames.append(_summarize(counts, zone, year, len(answers)))
    return pd.concat(frames, ignore_index=True)


def co_usage_shares(survey: pd.DataFrame, family: Family, alternative: str, year: int) -> pd.DataFrame:
    """Split respondents who answered into four exclusive groups for one pair."""
    if alternative not in family.open_source:
        raise ValueError(f"Unknown open-source option for this family: {alternative}")

    frames = []
    for zone, answers in _answered_by_zone(survey, family.columns[year]):
        selected = split_options(answers)
        microsoft = answers.index.isin(selected[selected.eq(family.microsoft)].index)
        other = answers.index.isin(selected[selected.eq(alternative)].index)
        counts = {
            "Les deux": int((microsoft & other).sum()),
            f"{family.microsoft} uniquement": int((microsoft & ~other).sum()),
            f"{alternative} uniquement": int((~microsoft & other).sum()),
            "Aucun des deux": int((~microsoft & ~other).sum()),
        }
        frames.append(_summarize(counts, zone, year, len(answers)))
    return pd.concat(frames, ignore_index=True)
