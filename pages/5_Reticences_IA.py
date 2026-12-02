"""Axis 5: reluctance towards AI. Why do respondents avoid AI tools at work or school?

This page only reads the filters, calls so_app.reticences / so_app.reticences_charts and shows the result.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import streamlit as st

from so_app import population, reticences, reticences_charts
from so_app.population import FRANCE, WESTERN_EUROPE
from so_app.reticences_charts import pct
from ui import common

st.set_page_config(page_title="Axis 5 · Reluctance towards AI", page_icon="🤔", layout="wide")

# Title = the message of the brief; population right under it.
st.title("In France, more respondents avoid AI, but most of those wary of it still use it")
st.caption(
    "Stack Overflow Developer Survey 2026 · respondents in France and Western Europe who answered the question "
    "\"Do you try to avoid using AI tools at work or school?\" (AIAvoid) · volunteers of an online survey"
)
st.markdown(
    "**Question for the DINUM:** to get AI tools adopted, French ones included, it needs to know what holds "
    "developers back. Each respondent chose **a single** main reason (or \"I don't avoid AI\"). The figures follow "
    "the filters on the left."
)
common.volunteer_note()

try:
    survey = reticences.add_profile_columns(common.get_zoned_survey(2026))
except FileNotFoundError as error:
    common.missing_data_stop(error)

# ---------------------------------------------------------------------------
# Filters
#
# Same technique as the course's Olist app and axis 2: a counter kept in st.session_state is part of
# every widget key; the reset button increments it, so the widgets are drawn again with their default
# values. Chosen values are copied into st.session_state["axe5_filters"] to find them again when the
# reader comes back from another page.
# ---------------------------------------------------------------------------

DEFAULTS = {"zone": FRANCE, **{dim: [] for dim in reticences.PROFILE_DIMENSIONS}}
if "axe5_filters" not in st.session_state:
    st.session_state.axe5_filters = dict(DEFAULTS)
if "axe5_filters_version" not in st.session_state:
    st.session_state.axe5_filters_version = 0


def reset_filters() -> None:
    """Callback of the reset button: runs before the next rerun draws the widgets."""
    st.session_state.axe5_filters = dict(DEFAULTS)
    st.session_state.axe5_filters_version += 1


saved = st.session_state.axe5_filters
version = st.session_state.axe5_filters_version
with st.sidebar:
    st.header("Axis 5 filters")
    zone = st.radio("Zone of the detailed views", population.ZONES, index=population.ZONES.index(saved["zone"]),
                    key=f"axe5_zone_{version}", horizontal=True,
                    help="For the \"Reluctance and use\" and \"By profile\" tabs. The France / Europe "
                         "comparison always shows both zones.")
    st.divider()
    st.caption("Restrict the respondents (empty = everyone):")
    chosen = {}
    for dim, (_, order) in reticences.PROFILE_DIMENSIONS.items():
        chosen[dim] = st.multiselect(dim, order, default=saved[dim], key=f"axe5_{dim}_{version}",
                                     placeholder="Everyone")
    st.caption(f"Each filter reduces the sample: below {population.MIN_N} respondents, a figure is flagged as "
               "fragile (decision 0008). The salary filter keeps only respondents who gave their salary.")
    st.button("Reset filters", on_click=reset_filters, width="stretch")

st.session_state.axe5_filters = {"zone": zone, **chosen}

selections = {reticences.PROFILE_DIMENSIONS[dim][0]: values for dim, values in chosen.items()}
filtered = reticences.filter_respondents(survey, selections)
active = [f"{dim}: {', '.join(values)}" for dim, values in chosen.items() if values]
who_suffix = f" ({'; '.join(active)})" if active else ""

shares = reticences.reason_shares(filtered)
in_zone = filtered[filtered["Zone"] == zone]
use_table = reticences.ai_use_by_reason(in_zone)

if shares.empty or set(shares["Zone"]) != set(population.ZONES):
    st.warning("No respondent in one of the two zones with these filters. Widen the selection.")
    st.stop()

# ---------------------------------------------------------------------------
# Key figures
# ---------------------------------------------------------------------------

not_avoiding = shares[shares["reason"] == reticences.NOT_AVOIDING_LABEL].set_index("Zone")
top_fr = reticences.top_avoiding_reason(shares, FRANCE)
share_using, n_avoiding = reticences_charts.share_using_among_avoiding(use_table)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Do not avoid AI · France", pct(not_avoiding.loc[FRANCE, "share"]))
k1.caption(f"2026 · n = {not_avoiding.loc[FRANCE, 'n_answered']:,} respondents in France")
k2.metric("Do not avoid AI · Western Europe", pct(not_avoiding.loc[WESTERN_EUROPE, "share"]))
k2.caption(f"2026 · n = {not_avoiding.loc[WESTERN_EUROPE, 'n_answered']:,} respondents in Western Europe")
k3.metric("Top reason for avoiding AI · France", pct(top_fr["share"]))
k3.caption(top_fr["reason"])
k4.metric(f"Still use AI · {zone}", pct(share_using))
k4.caption(f"among the {n_avoiding:,} respondents who cite a reluctance")

# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

tab_zone, tab_use, tab_profile, tab_method = st.tabs(
    ["France or Europe?", "Reluctance and use", "By profile", "Data and method"]
)

with tab_zone:
    st.markdown("**Do respondents in France avoid AI more, and for which reasons?** "
                "A title states a gap only when the 95% confidence intervals do not overlap.")
    fig = reticences_charts.fig_reasons_by_zone(shares)
    st.pyplot(fig)
    plt.close(fig)
    common.population_caption(population.Population(
        f"respondents in France and Western Europe who answered AIAvoid{who_suffix}", 2026,
        int(shares.groupby("Zone")["n_answered"].first().sum())))

with tab_use:
    st.markdown("**Do those who cite a reluctance still use AI?** Choosing a reason to avoid AI does not mean "
                "not using it.")
    if use_table.empty:
        st.info("No respondent with these filters.")
    else:
        fig = reticences_charts.fig_ai_use_by_reason(use_table, zone)
        st.pyplot(fig)
        plt.close(fig)
        common.population_caption(population.Population(
            f"respondents ({zone}) who answered AIAvoid and AISelect{who_suffix}", 2026,
            int(use_table["n_answered"].sum())))

with tab_profile:
    st.markdown("**Who avoids AI, and for which reason?** Choose an answer and a breakdown.")
    c1, c2 = st.columns(2)
    reason = c1.selectbox("Answer", reticences.REASONS, key=f"axe5_reason_{version}")
    dimension = c2.selectbox("Break down by", list(reticences.PROFILE_DIMENSIONS), key=f"axe5_dimension_{version}")
    table = reticences.reason_share_by_profile(in_zone, dimension, reason)
    if table.empty:
        st.info("No respondent with these filters.")
    else:
        fig = reticences_charts.fig_reason_by_profile(table, reason, dimension, zone)
        st.pyplot(fig)
        plt.close(fig)
        common.population_caption(population.Population(
            f"respondents ({zone}) who answered AIAvoid, with a known \"{dimension}\"{who_suffix}", 2026,
            int(table["n_answered"].sum())))

with tab_method:
    st.markdown(
        "- **Question**: *Do you try to avoid using AI tools or agents at work or school? Select the option below "
        "that most accurately reflects your reasoning.* (AIAvoid, single choice).\n"
        "- **Denominator**: respondents of the zone (and of the filters) who answered AIAvoid. The shares of a zone "
        "add up to 100%.\n"
        "- **Uses AI**: ticked at least one AI tool in AISelect; \"does not use\" = ticked only "
        "\"I don't use AI tools\".\n"
        "- **Threshold**: below 30 respondents, hatched bar and \"fragile\" mention (decision 0008).\n"
        "- **No comparison with 2025**: the question did not exist. Definitions: decision 0010."
    )
    show = shares.assign(share=shares["share"].map(pct), ci_low=shares["ci_low"].map(pct),
                         ci_high=shares["ci_high"].map(pct))
    st.dataframe(show, hide_index=True, width="stretch")
