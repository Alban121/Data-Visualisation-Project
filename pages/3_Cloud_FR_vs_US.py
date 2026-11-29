"""Axis 3: Cloud platforms — OVHcloud and Scaleway vs US hyperscalers.

This page only reads the filters, calls so_app.cloud / so_app.cloud_charts and renders the views.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import streamlit as st

from so_app import cloud, cloud_charts, population
from so_app.cloud_charts import pct
from so_app.population import FRANCE, WESTERN_EUROPE
from ui import common

st.set_page_config(page_title="Axis 3 · French Cloud vs US Hyperscalers", page_icon="☁️", layout="wide")

st.title("In France, OVHcloud is used 6x more than in Western Europe, but almost always alongside a US giant")
st.caption(
    "Stack Overflow Developer Survey 2026 · respondents in France and Western Europe who answered the cloud platform "
    "questions (CloudPlatHaveWorkedWith / CloudPlatWantToWorkWith) · online survey volunteers"
)
st.markdown(
    "**Question for DINUM:** Are French cloud providers (OVHcloud, Scaleway) gaining traction among respondents "
    "in France, and do they replace AWS, Azure, and Google Cloud or merely complement them? "
    "All figures update live based on the filters on the left."
)
st.info(
    "Respondents are volunteers from an online survey (Stack Overflow Developer Survey). "
    "Each share represents a share of respondents, not of all developers.",
    icon="ℹ️",
)

try:
    survey = cloud.add_profile_columns(common.get_zoned_survey(2026))
except FileNotFoundError as error:
    common.missing_data_stop(error)

# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------

DEFAULTS = {"zone": FRANCE, **{dim: [] for dim in cloud.PROFILE_DIMENSIONS}}
if "axe3_filters" not in st.session_state:
    st.session_state.axe3_filters = dict(DEFAULTS)
if "axe3_filters_version" not in st.session_state:
    st.session_state.axe3_filters_version = 0


def reset_filters() -> None:
    st.session_state.axe3_filters = dict(DEFAULTS)
    st.session_state.axe3_filters_version += 1


saved = st.session_state.axe3_filters
version = st.session_state.axe3_filters_version

with st.sidebar:
    st.header("Axis 3 Filters")
    zone = st.radio(
        "Zone for detailed views",
        population.ZONES,
        index=population.ZONES.index(saved["zone"]),
        format_func=lambda z: cloud.ZONE_LABELS_EN.get(z, z),
        key=f"axe3_zone_{version}",
        horizontal=True,
        help="Applies to 'Current vs Desired' and 'By Profile' tabs. "
        "The France vs Western Europe tab always displays both zones.",
    )
    st.divider()
    st.caption("Filter respondents (empty = all respondents):")
    chosen = {}
    for dim, (_, order) in cloud.PROFILE_DIMENSIONS.items():
        chosen[dim] = st.multiselect(
            dim,
            order,
            default=saved[dim],
            key=f"axe3_{dim}_{version}",
            placeholder="All respondents",
        )
    st.caption(
        f"Below {population.MIN_N} respondents, bars are hatched and flagged as fragile estimates."
    )
    st.button("Reset filters", on_click=reset_filters, use_container_width=True)

st.session_state.axe3_filters = {"zone": zone, **chosen}
zone_en = cloud.ZONE_LABELS_EN.get(zone, zone)

selections = {cloud.PROFILE_DIMENSIONS[dim][0]: values for dim, values in chosen.items()}
filtered = cloud.filter_respondents(survey, selections)
active = [f"{dim}: {', '.join(values)}" for dim, values in chosen.items() if values]
who_suffix = f" ({'; '.join(active)})" if active else ""

shares_have = cloud.platform_shares(filtered, column=cloud.HAVE_COL, by="Zone")
cooc = cloud.french_cloud_cooccurrence(filtered)
have_want = cloud.have_vs_want(filtered)

if shares_have.empty or set(shares_have["Zone"]) != set(population.ZONES):
    st.warning("No respondents in one of the two zones with these filters. Please broaden your selection.")
    st.stop()

# ---------------------------------------------------------------------------
# Key figures (KPIs)
# ---------------------------------------------------------------------------

ovh = shares_have[shares_have["platform"] == "OVHcloud"].set_index("Zone")
scw = shares_have[shares_have["platform"] == "Scaleway"].set_index("Zone")
cooc_fr = cooc[cooc["Zone"] == FRANCE].iloc[0]

k1, k2, k3, k4 = st.columns(4)
k1.metric("OVHcloud · France", pct(ovh.loc[FRANCE, "share"]))
k1.caption(
    f"n = {int(ovh.loc[FRANCE, 'n_answered'])} respondents (vs {pct(ovh.loc[WESTERN_EUROPE, 'share'])} in Western Europe)"
)

k2.metric("Scaleway · France", pct(scw.loc[FRANCE, "share"]))
k2.caption(
    f"n = {int(scw.loc[FRANCE, 'n_answered'])} respondents (vs {pct(scw.loc[WESTERN_EUROPE, 'share'])} in Western Europe)"
)

k3.metric("Use OVHcloud or Scaleway · France", f"{int(cooc_fr['n_french_cloud'])} resp.")
k3.caption(
    f"{pct(cooc_fr['n_french_cloud'] / ovh.loc[FRANCE, 'n_answered'])} of cloud respondents in France"
)

k4.metric("Combine French + US Cloud · France", pct(cooc_fr["share_with_us"], 0))
k4.caption(f"{int(cooc_fr['n_with_us'])} out of {int(cooc_fr['n_french_cloud'])} French cloud users")

# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

tab_zone, tab_combo, tab_want, tab_profile, tab_method = st.tabs(
    [
        "France vs Western Europe",
        "Complement or Replacement?",
        "Current vs Desired",
        "By Profile",
        "Data & Methodology",
    ]
)

with tab_zone:
    st.markdown(
        "**Do OVHcloud and Scaleway stand out in France compared to AWS, Azure, and Google Cloud?** "
        "The chart title automatically checks whether 95% confidence intervals overlap."
    )
    fig1 = cloud_charts.fig_platforms_by_zone(shares_have)
    st.pyplot(fig1)
    plt.close(fig1)
    n_tot = int(shares_have.groupby("Zone")["n_answered"].first().sum())
    st.caption(
        f"Population: respondents in France and Western Europe who answered CloudPlatHaveWorkedWith{who_suffix}, "
        f"2026 survey, n = {n_tot:,} respondents."
    )

with tab_combo:
    st.markdown(
        "**Do French users of OVHcloud or Scaleway drop US hyperscalers?** "
        "Co-usage analysis with AWS, Microsoft Azure, and Google Cloud."
    )
    fig2 = cloud_charts.fig_cooccurrence(cooc)
    st.pyplot(fig2)
    plt.close(fig2)
    st.caption(
        f"Population: respondents in France using OVHcloud or Scaleway{who_suffix}, "
        f"2026 survey, n = {int(cooc_fr['n_french_cloud'])} respondents."
    )

with tab_want:
    st.markdown(
        f"**Do respondents ({zone_en}) want to adopt OVHcloud and Scaleway next year?** "
        "Comparison between platforms currently used (`HaveWorkedWith`) and desired (`WantToWorkWith`)."
    )
    fig3 = cloud_charts.fig_have_vs_want(have_want, zone)
    st.pyplot(fig3)
    plt.close(fig3)
    sub_zone = have_want[have_want["Zone"] == zone]
    n_have_z = int(sub_zone["n_answered_have"].dropna().iloc[0]) if not sub_zone["n_answered_have"].dropna().empty else 0
    st.caption(
        f"Population: respondents ({zone_en}) who answered the cloud platform questions{who_suffix}, "
        f"2026 survey, n = {n_have_z:,} respondents."
    )

with tab_profile:
    st.markdown(f"**Who uses OVHcloud or Scaleway ({zone_en})?** Choose a breakdown dimension.")
    dimension = st.selectbox(
        "Break down by",
        list(cloud.PROFILE_DIMENSIONS),
        key=f"axe3_dimension_{version}",
    )
    in_zone = filtered[filtered["Zone"] == zone]
    prof_table = cloud.french_cloud_by_profile(in_zone, dimension)
    if prof_table.empty:
        st.info("No respondents match the current filters.")
    else:
        fig4 = cloud_charts.fig_french_cloud_by_profile(prof_table, dimension, zone)
        st.pyplot(fig4)
        plt.close(fig4)
        st.caption(
            f"Population: respondents ({zone_en}) who answered CloudPlatHaveWorkedWith with known '{dimension}'{who_suffix}, "
            f"2026 survey, n = {int(prof_table['n_answered'].sum()):,} respondents."
        )

with tab_method:
    st.markdown(
        "- **2026 Survey Questions**: *Which cloud platforms have you done extensive development work in over the past year, "
        "and which do you want to work in over the next year?* (`CloudPlatHaveWorkedWith` and `CloudPlatWantToWorkWith`, `;`-separated).\n"
        "- **Denominator**: respondents in the selected zone (and active filters) who answered the corresponding cloud question.\n"
        "- **French providers tracked**: OVHcloud and Scaleway (Decision 0004). Hetzner (Germany) is included as a European benchmark.\n"
        "- **No 2025 comparison for French providers**: OVHcloud and Scaleway were not listed as options in the 2025 questionnaire.\n"
        "- **Statistical threshold**: below 30 respondents, bars are hatched and flagged as fragile estimates."
    )
    table_show = shares_have[["zone_en", "label", "n_selecting", "n_answered", "share", "ci_low", "ci_high"]].copy()
    table_show.columns = ["Zone", "Platform", "Users (k)", "Respondents (n)", "Share", "95% CI Low", "95% CI High"]
    table_show["Share"] = table_show["Share"].map(pct)
    table_show["95% CI Low"] = table_show["95% CI Low"].map(pct)
    table_show["95% CI High"] = table_show["95% CI High"].map(pct)
    st.dataframe(table_show, hide_index=True, use_container_width=True)