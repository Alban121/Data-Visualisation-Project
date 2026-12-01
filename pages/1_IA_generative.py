"""Axis 1: generative AI. Mistral AI compared with the American model vendors.

This page only reads the filters, calls so_app.llm / so_app.llm_charts and shows the result.
Everything it displays is in English (decision 0018); the data keep the shared French zone labels,
translated for display by llm_charts.zone_label().
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from so_app import llm, llm_charts, population
from so_app.llm_charts import pct, zone_label
from so_app.population import FRANCE, WESTERN_EUROPE
from ui import common

st.set_page_config(page_title="Axis 1 · Generative AI", page_icon="🧠", layout="wide")

st.title("Mistral AI: used 2.5 times more in France, but almost always alongside an American model")
st.caption(
    "Stack Overflow Developer Survey 2026 · respondents from France and Western Europe who answered the question "
    "on the LLM model vendors they use at work · volunteers of an online survey"
)
st.markdown(
    "**Question for the DINUM:** do developers in France use a French AI model vendor, do they want to keep "
    "using it, and do they use it instead of the American models or on top of them? "
    "The figures below follow the filters on the left."
)
st.info(
    "Respondents are volunteers of an online survey (Stack Overflow Developer Survey). Every share is a share of "
    "the respondents, not of all developers.",
    icon="ℹ️",
)

try:
    survey = common.get_zoned_survey(2026)
except FileNotFoundError as error:
    common.missing_data_stop(error)

# ---------------------------------------------------------------------------
# Filters (same technique as axis 2 and the course's Olist app):
# a counter in st.session_state is part of every widget key; the reset button increments it so the
# widgets are redrawn with their defaults. Chosen values are kept in st.session_state["axe1_filters"]
# to find them again when coming back from another page.
# ---------------------------------------------------------------------------

vendors = llm.all_vendors(survey)
DEFAULTS = {"vendor": llm.FRENCH_VENDOR, "zone": FRANCE, "experience": []}
if "axe1_filters" not in st.session_state:
    st.session_state.axe1_filters = dict(DEFAULTS)
if "axe1_filters_version" not in st.session_state:
    st.session_state.axe1_filters_version = 0


def reset_filters() -> None:
    """Callback of the reset button: runs before the next rerun draws the widgets."""
    st.session_state.axe1_filters = dict(DEFAULTS)
    st.session_state.axe1_filters_version += 1


saved = st.session_state.axe1_filters
version = st.session_state.axe1_filters_version
with st.sidebar:
    st.header("Axis 1 filters")
    vendor = st.selectbox("Highlighted vendor", vendors, index=vendors.index(saved["vendor"]),
                          key=f"axe1_vendor_{version}",
                          help="Every figure colours this vendor and compares it with the others.")
    zone = st.radio("Zone of the detailed views", population.ZONES, index=population.ZONES.index(saved["zone"]),
                    key=f"axe1_zone_{version}", horizontal=True, format_func=zone_label,
                    help="For the market and loyalty views. The France / Europe comparison always shows both zones.")
    experience = st.multiselect("Professional experience", population.EXPERIENCE_LABELS,
                                default=saved["experience"], key=f"axe1_experience_{version}",
                                format_func=llm_charts.experience_label, placeholder="All experience levels")
    st.button("Reset filters", on_click=reset_filters)

st.session_state.axe1_filters = {"vendor": vendor, "zone": zone, "experience": experience}

data = llm.filter_respondents(survey, experience)
who_suffix = (f" (experience: {', '.join(llm_charts.experience_label(b) for b in experience)})"
              if experience else "")
zone_name = zone_label(zone)

counts = data.groupby("Zone")[llm.USED].count().reindex(population.ZONES).fillna(0).astype(int)
if counts.sum() == 0:
    st.warning("No respondent matches these filters. Remove a filter to continue.")
    st.stop()

st.markdown(
    f"**Selected respondents{who_suffix}** who answered the question on the vendors used: "
    f"France n = {counts[FRANCE]}, Western Europe n = {counts[WESTERN_EUROPE]} (2026 survey)."
)
if experience and counts[FRANCE] < population.MIN_N:
    st.warning(f"Fewer than {population.MIN_N} respondents in France with these filters: the figures are fragile.")


def show(fig: plt.Figure) -> None:
    """Display a matplotlib figure and free its memory."""
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def caption(who: str, n: int) -> None:
    """Population line under a figure: who, which year, how many respondents."""
    st.caption(llm_charts.population_caption(who, n))


# ---------------------------------------------------------------------------
# Key figures
# ---------------------------------------------------------------------------

k = llm.key_figures(data, vendor)
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"{vendor} used · France", pct(k["used_fr"], 1), help=f"n = {k['n_used_fr']} respondents")
c2.metric(f"{vendor} used · Western Europe", pct(k["used_eo"], 1), help=f"n = {k['n_used_eo']} respondents")
ratio = "–" if pd.isna(k["ratio_used"]) else f"× {llm_charts.ratio(k['ratio_used'])}"
c3.metric("France / Europe ratio", ratio,
          help="Clear gap (the 95% intervals are apart)." if k["gap_is_clear"] else
               "No clear gap: the 95% intervals overlap.")
c4.metric("Also use an American model · France", pct(k["with_us_fr"]),
          help=f"among the {k['n_users_fr']} {vendor} users in France")

# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

zone_is_empty = counts[zone] == 0

tab_gap, tab_market, tab_loyalty, tab_along, tab_data = st.tabs(
    ["France or Europe?", "The market", "Loyalty and attraction", "Instead or on top?", "Data and method"]
)

with tab_gap:
    st.subheader("A French specificity?")
    show(llm_charts.fig_france_vs_europe(data, vendor))
    caption(f"respondents from France and Western Europe who answered the question on model vendors{who_suffix}",
            int(counts.sum()))
    st.markdown(
        "**What we see.** The share of respondents who used the vendor last year, then the share who want to use "
        "it next year, in France and in its neighbours. The lines give the 95% confidence interval: when they do "
        "not overlap, the gap is not due to the chance of the sample."
    )

with tab_market:
    st.subheader("Used last year, wanted next year")
    if zone_is_empty:
        st.info(f"No respondent in {zone_name} with these filters.")
    else:
        show(llm_charts.fig_used_vs_wanted(data, zone=zone, highlight=vendor))
    caption(f"respondents ({zone_name}) who answered the question on model vendors{who_suffix}", int(counts[zone]))
    st.markdown(
        "**How to read.** Hollow dot: share of users last year. Full dot: share who want to use it next year. "
        "Arrow to the right: the vendor attracts more people than it has users."
    )

with tab_loyalty:
    st.subheader("Do users want to keep it? Do non-users want to try it?")
    if zone_is_empty:
        st.info(f"No respondent in {zone_name} with these filters.")
    else:
        show(llm_charts.fig_loyalty(data, zone=zone, highlight=vendor))
    loyalty = llm.loyalty(data, [vendor]).set_index("Zone")
    caption(f"{vendor} users ({zone_name}) who also answered the \"wanted\" question{who_suffix}",
            int(loyalty.loc[zone, "n_users"]))
    st.markdown(
        "**Definitions.** Among respondents who answered both questions: **loyalty** is the share of users who "
        "name the vendor again for next year (Stack Overflow's \"Admired\" indicator, divided by the users); "
        "**attraction** is the share of non-users who want to try it."
    )

with tab_along:
    st.subheader(f"{vendor}: instead of the American models, or on top of them?")
    show(llm_charts.fig_alongside_us(data, vendor))
    along = llm.alongside_us_vendors(data, vendor).set_index("Zone")
    caption(f"{vendor} users in France{who_suffix}", int(along.loc[FRANCE, "n_users"]))
    st.markdown(
        "**Why it matters for the DINUM.** If the users of a French vendor used it alone, it would replace the "
        "American models. If they use it on top of them, it complements them: the dependence on American vendors "
        "stays the same."
    )

with tab_data:
    st.subheader("The tables behind the figures")
    st.caption("Each table gives the counts and the denominator. Downloadable as CSV.")
    tables = {
        "usage_and_intent": llm.usage_and_intent(data),
        "loyalty_and_attraction": llm.loyalty(data),
        f"alongside_american_models_{vendor}": llm.alongside_us_vendors(data, vendor),
    }
    for name, frame in tables.items():
        with st.expander(name.replace("_", " ").capitalize()):
            shown = frame.assign(Zone=frame["Zone"].map(zone_label))
            st.dataframe(shown, hide_index=True, width="stretch")
            st.download_button("Download as CSV", shown.to_csv(index=False).encode("utf-8"),
                               file_name=f"axis1_{name}.csv", mime="text/csv", key=f"axe1_dl_{name}")

    st.subheader("Method and limits")
    st.markdown(
        f"""
- **Question used** (2026 survey): "Which LLM model vendors for AI tools have you used for work in the past
  year? Which would you like to use next year?" Columns `{llm.USED}`, `{llm.WANTED}` and `{llm.ADMIRED}`
  (intersection of the two, published by Stack Overflow).
- **Denominator**: for each share, the respondents of the zone who answered **this** question. It changes from
  one question to another and is always shown.
- **American vendors**: {", ".join(llm.US_VENDORS)}.
- **Threshold**: below {population.MIN_N} respondents, a figure is hatched or flagged as fragile (decision 0008).
- **No comparison with 2025** in this version: it requires a harmonisation of the answer lists written in
  `docs/HARMONISATION.md` (decision 0011).
- **Observation, not cause**: the survey shows who uses what, not why (price, language, sovereignty, employer
  policy). Respondents are volunteers, not all developers.
"""
    )
