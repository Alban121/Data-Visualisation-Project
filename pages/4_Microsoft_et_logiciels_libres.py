"""Axis 4 Streamlit page. Calculations and figures live in so_app."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from so_app import microsoft, microsoft_charts, population
from ui import common

st.set_page_config(page_title="Axis 4 · Microsoft and open source", layout="wide")
st.title("Microsoft ecosystem and open-source software")
st.write(
    "For the DINUM, reported uses give an idea of the pool of skills around the open-source software it "
    "supports. Compare the tools cited in France and in the eleven other Western European countries."
)
common.volunteer_note()

DEFAULT_FILTERS = {
    "family": next(iter(microsoft.FAMILIES)), "bands": [], "alternatives": {}, "history_zone": population.FRANCE,
}
if "axe4_filters" not in st.session_state:
    st.session_state.axe4_filters = DEFAULT_FILTERS.copy()
if "axe4_filters_version" not in st.session_state:
    st.session_state.axe4_filters_version = 0


def reset_filters() -> None:
    st.session_state.axe4_filters = DEFAULT_FILTERS.copy()
    st.session_state.axe4_filters_version += 1


def filtered_survey(year: int, bands: list[str]) -> pd.DataFrame:
    survey = common.get_zoned_survey(year, microsoft.survey_columns(year))
    return microsoft.filter_experience(survey, bands)


saved = st.session_state.axe4_filters
version = st.session_state.axe4_filters_version
family_names = list(microsoft.FAMILIES)

with st.sidebar:
    st.header("Axis 4 filters")
    family_name = st.selectbox(
        "Technology family", family_names, index=family_names.index(saved["family"]),
        key=f"axe4_family_{version}",
    )
    bands = st.multiselect(
        "Professional experience", population.EXPERIENCE_LABELS, default=saved["bands"],
        placeholder="All experience levels", key=f"axe4_bands_{version}",
        help="With no selection, respondents whose experience is unknown are included.",
    )
    st.button("Reset filters", on_click=reset_filters, width="stretch")

try:
    survey_2026 = filtered_survey(2026, bands)
except FileNotFoundError as error:
    common.missing_data_stop(error)

family = microsoft.FAMILIES[family_name]
profile = f"experience {' or '.join(bands)}" if bands else "all experience levels"


def show_figure(table: pd.DataFrame, group: str) -> None:
    if table["n_answered"].any():
        fig = microsoft_charts.share_bars(table, group)
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.info("No answer to this question with the chosen filters.")

    for row in table.drop_duplicates(["Zone", "year"]).itertuples(index=False):
        who = f"{row.Zone}, {profile}, who reported a use in the \"{family_name}\" family"
        if row.n_answered:
            common.population_caption(population.Population(who, row.year, row.n_answered))
        else:
            st.caption(f"{row.Zone}, {row.year} survey, {profile} · n = 0 answers to the usage question.")


tab_usage, tab_pairs, tab_history = st.tabs(["Use in 2026", "Co-use in 2026", "2025–2026 comparison"])

with tab_usage:
    if family_name == DEFAULT_FILTERS["family"] and not bands:
        st.subheader("In France, SQL Server is cited less and PostgreSQL more")
    else:
        st.subheader("Which tools are cited in each zone?")
    st.caption("Respondents could select several tools.")
    show_figure(microsoft.usage_shares(survey_2026, family, 2026), "Zone")

with tab_pairs:
    st.subheader("Are the two tools cited by the same people?")
    alternative = st.selectbox(
        f"Tool to compare with {family.microsoft}", family.open_source,
        index=family.open_source.index(saved["alternatives"].get(family_name, family.open_source[0])),
        key=f"axe4_alternative_{family_name}_{version}",
    )
    st.caption("\"Only\" refers to the two selected tools. The two uses may belong to different projects.")
    show_figure(microsoft.co_usage_shares(survey_2026, family, alternative, 2026), "Zone")

with tab_history:
    st.subheader("Do usage shares differ between the two editions?")
    history_zone = st.radio(
        "Zone compared between the two years", population.ZONES,
        index=population.ZONES.index(saved["history_zone"]), horizontal=True, key=f"axe4_history_zone_{version}",
    )
    try:
        survey_2025 = filtered_survey(2025, bands)
    except FileNotFoundError:
        st.info("Download the 2025 survey to show the comparison.")
        st.code("uv run python get_data.py --year 2025", language="bash")
    else:
        comparisons = pd.concat(
            [microsoft.usage_shares(survey, family, year) for year, survey in ((2025, survey_2025), (2026, survey_2026))],
            ignore_index=True,
        )
        st.caption("Each edition surveys a sample of volunteers. The shares compare these two samples.")
        show_figure(comparisons.loc[comparisons["Zone"].eq(history_zone)], "year")

st.session_state.axe4_filters = {
    "family": family_name, "bands": bands, "alternatives": {**saved["alternatives"], family_name: alternative},
    "history_zone": history_zone,
}

with st.expander("Data and method"):
    st.markdown(
        "- Data come from the Stack Overflow Developer Survey, 2025 and 2026 editions.\n"
        "- Shares are computed over respondents who reported at least one tool used in the chosen family, "
        "whichever the tool.\n"
        "- C# and ASP.NET Core represent the Microsoft ecosystem in this selection. "
        "ASP.NET Core and the reference implementations of C# are also open source.\n"
        f"- Below {population.MIN_N} respondents, bars are hatched and figures flagged as fragile.\n"
        "- The harmonised columns and answers are detailed in `docs/HARMONISATION.md`."
    )
