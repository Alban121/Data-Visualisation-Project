"""Multiple-choice questions: answers such as "Python;SQL;Bash" in a single cell.

The denominator of a share is always the respondents who answered the question
(a non-empty cell), never all respondents of the zone.
"""

from __future__ import annotations

import pandas as pd

SEPARATOR = ";"


def split_options(answers: pd.Series) -> pd.Series:
    """One row per (respondent, option) selected. Empty answers are dropped.

    The index of the result is the respondent's index, repeated for each option.
    """
    return answers.dropna().str.split(SEPARATOR).explode().str.strip()


def has_option(answers: pd.Series, option: str) -> pd.Series:
    """Boolean Series: did the respondent select exactly this option? NaN answers give False."""
    return answers.fillna("").str.split(SEPARATOR).apply(lambda opts: option in opts)


def count_options(answers: pd.Series) -> pd.Series:
    """Number of options selected by each respondent who answered (NaN answers are dropped)."""
    return answers.dropna().str.split(SEPARATOR).str.len()


def share_selecting(df: pd.DataFrame, column: str, by: str | None = None) -> pd.DataFrame:
    """Share of respondents who selected each option of a multiple-choice column.

    Returns one row per option (and per group if `by` is given) with:
    - n_selecting: respondents who selected the option,
    - n_answered: respondents who answered the question (the denominator),
    - share: n_selecting / n_answered, between 0 and 1.
    """
    answered = df[df[column].notna()]
    groups = [(None, answered)] if by is None else answered.groupby(by, observed=True)
    frames = []
    for key, part in groups:
        counts = split_options(part[column]).value_counts()
        frame = counts.rename("n_selecting").rename_axis("option").reset_index()
        frame["n_answered"] = len(part)
        frame["share"] = frame["n_selecting"] / frame["n_answered"]
        if by is not None:
            frame.insert(0, by, key)
        frames.append(frame)
    columns = ([by] if by else []) + ["option", "n_selecting", "n_answered", "share"]
    if not frames:
        return pd.DataFrame(columns=columns)
    return pd.concat(frames, ignore_index=True)[columns]
