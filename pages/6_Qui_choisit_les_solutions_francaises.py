"""Axis 6: who chooses French solutions? Role in tool purchases, organisation size, sector, experience.

This page only reads the filters, calls so_app.choix / so_app.choix_charts and shows the result.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import streamlit as st

from so_app import choix, choix_charts, population
from so_app.population import FRANCE, WESTERN_EUROPE
from so_app.style import pct
from ui import common

st.set_page_config(page_title="Axis 6 · Who chooses French solutions?", page_icon="🇫🇷", layout="wide")

st.title("The French lead holds in every profile, and it is strongest among those who decide on tool purchases")
st.caption(
    "Stack Overflow Developer Survey 2026 · respondents in France and Western Europe who answered at least one of "
    "the questions on AI models, cloud or coding agents · volunteers of an online survey"
)
st.markdown(
    "**Question for the DINUM:** where should French solutions (Mistral AI, OVHcloud, Scaleway, Mistral Vibe) be "
    "pushed? This page looks at **who** already uses them: by role in choosing tools, organisation size, sector "
    "and experience. The figures follow the filters on the left."
)
common.volunteer_note()

try:
    survey = choix.add_profile_columns(common.get_zoned_survey(2026))
except FileNotFoundError as error:
    common.missing_data_stop(error)

# ---------------------------------------------------------------------------
# Filters (same technique as axes 2 and 5: a counter in the widget keys for the reset button,
# chosen values kept in st.session_state["axe6_filters"] to find them again after visiting another page).
# ---------------------------------------------------------------------------

DEFAULTS = {"zone": FRANCE, "indicator": choix.ANY_FRENCH, **{dim: [] for dim in choix.PROFILE_DIMENSIONS}}
if "axe6_filters" not in st.session_state:
    st.session_state.axe6_filters = dict(DEFAULTS)
if "axe6_filters_version" not in st.session_state:
    st.session_state.axe6_filters_version = 0


def reset_filters() -> None:
    """Callback of the reset button: runs before the next rerun draws the widgets."""
    st.session_state.axe6_filters = dict(DEFAULTS)
    st.session_state.axe6_filters_version += 1


saved = st.session_state.axe6_filters
version = st.session_state.axe6_filters_version
with st.sidebar:
    st.header("Axis 6 filters")
    indicator = st.selectbox("Solution tracked", choix.INDICATORS,
                             index=choix.INDICATORS.index(saved["indicator"]), key=f"axe6_indicator_{version}",
                             help="\"At least one French solution\": Mistral AI, OVHcloud, Scaleway or "
                                  "Mistral Vibe.")
    zone = st.radio("Zone of the \"Which solution?\" view", population.ZONES,
                    index=population.ZONES.index(saved["zone"]), key=f"axe6_zone_{version}", horizontal=True)
    st.divider()
    st.caption("Restrict respondents (empty = everyone):")
    chosen = {}
    for dim, (_, order) in choix.PROFILE_DIMENSIONS.items():
        chosen[dim] = st.multiselect(dim, order, default=saved[dim], key=f"axe6_{dim}_{version}",
                                     placeholder="Everyone")
    st.caption(f"Each filter reduces the count: below {population.MIN_N} respondents, a figure is flagged as "
               "fragile (decision 0008).")
    st.button("Reset filters", on_click=reset_filters, width="stretch")

st.session_state.axe6_filters = {"zone": zone, "indicator": indicator, **chosen}

selections = {choix.PROFILE_DIMENSIONS[dim][0]: values for dim, values in chosen.items()}
filtered = choix.filter_respondents(survey, selections)
active = [f"{dim}: {', '.join(values)}" for dim, values in chosen.items() if values]
who_suffix = f" ({'; '.join(active)})" if active else ""

overall = choix.share_by_zone(filtered, indicator).set_index("Zone")
if (overall["n_answered"] == 0).any():
    st.warning("No respondent in one of the two zones with these filters. Widen the selection.")
    st.stop()

# ---------------------------------------------------------------------------
# Key figures
# ---------------------------------------------------------------------------

roles = choix.share_by_group(filtered, "Role in choosing tools", indicator)
fr_roles = roles[roles["Zone"] == FRANCE].set_index("group")

k1, k2, k3, k4 = st.columns(4)
k1.metric("France", pct(overall.loc[FRANCE, "share"]), help=indicator)
k1.caption(f"{indicator} · 2026 · n = {overall.loc[FRANCE, 'n_answered']:,} respondents")
k2.metric("Western Europe", pct(overall.loc[WESTERN_EUROPE, "share"]), help=indicator)
k2.caption(f"{indicator} · 2026 · n = {overall.loc[WESTERN_EUROPE, 'n_answered']:,} respondents")
for col, role in [(k3, choix.DECIDES), (k4, choix.INFLUENCES)]:
    if role in fr_roles.index:
        col.metric(f"France · {role}", pct(fr_roles.loc[role, "share"]))
        col.caption(f"{indicator} · 2026 · n = {fr_roles.loc[role, 'n_answered']:,} respondents"
                    + ("" if fr_roles.loc[role, "reliable"] else " (fragile)"))

# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

tab_role, tab_profile, tab_solution, tab_method = st.tabs(
    ["Who decides?", "By organisation", "Which solution?", "Data and method"]
)

with tab_role:
    st.markdown("**Do those who choose tools use French solutions more?** "
                "Each respondent is placed in the highest role ticked at the PurchasePower question. "
                "A title only states a gap when the 95% confidence intervals do not overlap.")
    fig = choix_charts.fig_share_by_group(roles, "Role in choosing tools", indicator)
    st.pyplot(fig)
    plt.close(fig)
    common.population_caption(population.Population(
        f"respondents in France and Western Europe who answered PurchasePower and at least one of the three "
        f"questions{who_suffix}", 2026,
        int(roles["n_answered"].sum())))
    with st.expander("Is it only an effect of organisation size? (France)"):
        st.markdown("Freelancers choose their tools alone. Deciders are therefore compared with the others "
                    "**at equal organisation size**.")
        check = choix.deciders_vs_others(filtered[filtered["Zone"] == FRANCE], indicator)
        st.dataframe(check.assign(share_deciders=check["share_deciders"].map(pct),
                                  share_others=check["share_others"].map(pct))
                     .rename(columns={"OrgSizeGroup": "Size", "share_deciders": "Deciders",
                                      "share_others": "Others", "n_deciders": "n deciders", "n_others": "n others"}),
                     hide_index=True, width="stretch")
        common.population_caption(population.Population(
            f"respondents in France who answered PurchasePower and OrgSize{who_suffix}", 2026,
            int(check["n_deciders"].sum() + check["n_others"].sum())))

with tab_profile:
    st.markdown("**In which kinds of organisations are French solutions used?**")
    dimension = st.selectbox("Break down by", [d for d in choix.PROFILE_DIMENSIONS if d != "Role in choosing tools"],
                             key=f"axe6_dimension_{version}")
    table = choix.share_by_group(filtered, dimension, indicator)
    if table.empty:
        st.info("No respondent with these filters.")
    else:
        fig = choix_charts.fig_share_by_group(table, dimension, indicator)
        st.pyplot(fig)
        plt.close(fig)
        common.population_caption(population.Population(
            f"respondents in France and Western Europe with a known \"{dimension}\" profile{who_suffix}", 2026,
            int(table["n_answered"].sum())))

with tab_solution:
    st.markdown(f"**Which French solution, and among whom?** ({zone})")
    dimension2 = st.selectbox("Break down by", list(choix.PROFILE_DIMENSIONS), key=f"axe6_dimension2_{version}")
    table2 = choix.solutions_by_group(filtered[filtered["Zone"] == zone], dimension2)
    if table2.empty:
        st.info("No respondent with these filters.")
    else:
        fig = choix_charts.fig_solutions_by_group(table2, dimension2, zone)
        st.pyplot(fig)
        plt.close(fig)
        n_any = int(filtered[(filtered["Zone"] == zone) & filtered[choix.ANY_FRENCH].notna()
                             & filtered[choix.PROFILE_DIMENSIONS[dimension2][0]].notna()].shape[0])
        common.population_caption(population.Population(
            f"respondents ({zone}) who answered at least one of the three questions, with a known "
            f"\"{dimension2}\" profile{who_suffix}", 2026, n_any))

with tab_method:
    st.markdown(
        "- **French solutions tracked** (decision 0004): Mistral AI (LLMHaveWorkedWith), OVHcloud and Scaleway "
        "(CloudPlatHaveWorkedWith), Mistral Vibe (AICodeAgentHaveWorkedWith). \"Used\" = ticked it for the past "
        "year.\n"
        "- **Denominators**: for one solution, respondents who answered its question; for \"at least one French "
        "solution\", those who answered at least one of the three questions.\n"
        "- **Role in choosing tools** (PurchasePower, multiple choice): highest role ticked, in the order decides "
        "or manages the budget > evaluates or recommends > gives feedback > no role.\n"
        "- **Sector**: 24 sectors grouped into 5; the public sector alone (Government) has only 21 respondents in "
        "France, so it is grouped with research and education.\n"
        "- **Threshold**: below 30 respondents, hatched bar and \"fragile\" flag (decision 0008).\n"
        "- **No comparison with 2025**: PurchasePower does not exist in 2025 (PurchaseInfluence asks another "
        "question) and Mistral Vibe is not listed. Definitions: decision 0012."
    )
    st.dataframe(roles.assign(share=roles["share"].map(pct), ci_low=roles["ci_low"].map(pct),
                              ci_high=roles["ci_high"].map(pct)), hide_index=True, width="stretch")
