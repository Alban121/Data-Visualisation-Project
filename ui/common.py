"""Streamlit helpers shared by every page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import get_data
from so_app import data, population


@st.cache_resource(show_spinner="First launch: downloading the survey (about 1 minute)…")
def ensure_survey_files(year: int) -> None:
    """Download the answers and schema of one year if they are missing (once per server, decision 0021).

    A failed download is turned into FileNotFoundError, which every page already shows with missing_data_stop.
    It is not cached, so the next run tries again.
    """
    try:
        get_data.fetch(year, names=data.SURVEY_FILES[year], log=lambda _message: None)
    except (OSError, RuntimeError) as error:
        raise FileNotFoundError(f"the {year} survey could not be downloaded ({error})") from error


@st.cache_data(show_spinner="Loading the survey…")
def get_survey(year: int = 2026, columns: tuple[str, ...] | None = None) -> pd.DataFrame:
    """Survey answers cached per year and requested column set, downloaded first if missing."""
    ensure_survey_files(year)
    return data.load_survey(year, columns=columns)


@st.cache_data(show_spinner=False)
def get_zoned_survey(year: int = 2026, columns: tuple[str, ...] | None = None) -> pd.DataFrame:
    """France and Western Europe respondents, with zone, experience band and requested columns."""
    if columns is not None:
        columns = (*columns, "Country", "WorkExp")
    return population.add_experience_band(population.keep_zones(get_survey(year, columns)))


def volunteer_note() -> None:
    """Reminder shown on every page (rigour requirement 3 of the brief)."""
    st.info(population.VOLUNTEER_NOTE, icon="ℹ️")


def population_caption(pop: population.Population) -> None:
    """Caption under a figure: who, which year, how many respondents."""
    st.caption(pop.caption())


def missing_data_stop(error: FileNotFoundError) -> None:
    """Friendly message when get_data.py has not been run yet."""
    st.error(f"Data not found: {error}")
    st.code("uv run python get_data.py", language="bash")
    st.stop()
