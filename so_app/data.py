"""Loading the survey files downloaded by get_data.py."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

SURVEY_FILES = {
    2026: ("survey_results_public.csv", "survey_results_schema.csv"),
    2025: ("results.csv", "schema.csv"),
}


def _path(year: int, index: int, data_dir: Path | None = None) -> Path:
    if year not in SURVEY_FILES:
        raise ValueError(f"No survey file known for {year}; expected one of {sorted(SURVEY_FILES)}")
    path = (data_dir or DATA_DIR) / str(year) / SURVEY_FILES[year][index]
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing. Run `uv run python get_data.py` first.")
    return path


def load_survey(
    year: int = 2026, data_dir: Path | None = None, *, columns: tuple[str, ...] | None = None,
) -> pd.DataFrame:
    """Return the raw answers of one survey year, one row per respondent.

    Columns are kept as published. Pass columns to load only a subset. Numeric questions
    answered as text (WorkExp, YearsCode) are converted to numbers; other answers become NaN.
    """
    df = pd.read_csv(_path(year, 0, data_dir), usecols=columns, low_memory=False)
    for col in ("WorkExp", "YearsCode"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def load_schema(year: int = 2026, data_dir: Path | None = None) -> pd.DataFrame:
    """Return the questionnaire of one survey year (one row per column of the answers file)."""
    return pd.read_csv(_path(year, 1, data_dir))
