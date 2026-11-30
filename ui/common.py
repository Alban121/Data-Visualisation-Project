"""Streamlit helpers shared by every page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from so_app import data, population


@st.cache_data(show_spinner="Chargement de l'enquête…")
def get_survey(year: int = 2026) -> pd.DataFrame:
    """Survey answers of one year, read once per server and shared by all pages and users."""
    return data.load_survey(year)


@st.cache_data(show_spinner=False)
def get_zoned_survey(year: int = 2026) -> pd.DataFrame:
    """France and Western Europe respondents only, with `Zone` and `ExperienceBand` columns."""
    return population.add_experience_band(population.keep_zones(get_survey(year)))


def volunteer_note() -> None:
    """Reminder shown on every page (rigour requirement 3 of the brief)."""
    st.info(population.VOLUNTEER_NOTE, icon="ℹ️")


def population_caption(pop: population.Population) -> None:
    """Caption under a figure: who, which year, how many respondents."""
    st.caption(pop.caption())


def missing_data_stop(error: FileNotFoundError) -> None:
    """Friendly message when get_data.py has not been run yet."""
    st.error(f"Données introuvables : {error}")
    st.code("uv run python get_data.py", language="bash")
    st.stop()
