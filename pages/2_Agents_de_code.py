"""Axis 2: coding agents. Mistral Vibe compared with GitHub Copilot, Claude Code and the others.

This page only reads the filters, calls so_app.agents / so_app.agents_charts and shows the result.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from so_app import agents, agents_charts, population
from so_app.agents_charts import pct
from so_app.population import FRANCE, WESTERN_EUROPE
from ui import common

st.set_page_config(page_title="Axis 2 · Coding agents", page_icon="🤖", layout="wide")

# Title = the message of the brief (as in the course's Olist app); population right under it.
st.title("Mistral Vibe: used 2.9 times more in France, but alongside American agents")
st.caption(
    "Stack Overflow Developer Survey 2026 · respondents in France and Western Europe who answered the coding "
    "agents question · volunteers of an online survey"
)
st.markdown(
    "**Question for the DINUM:** do developers in France have room for a French coding agent, and with whom "
    "should it push? Mistral Vibe is compared with American agents (Claude Code, GitHub Copilot, Cursor, "
    "OpenAI Codex…). The figures below follow the filters on the left."
)
common.volunteer_note()

try:
    survey = agents.add_profile_columns(common.get_zoned_survey(2026))
except FileNotFoundError as error:
    common.missing_data_stop(error)

# ---------------------------------------------------------------------------
# Filters
#
# Same technique as the course's Olist app: a counter kept in st.session_state is part of every
# widget key. The reset button increments it, so Streamlit sees new widgets and draws them with
# their default values. The chosen values are also copied into st.session_state["axe2_filters"],
# so they are found again when the reader comes back from another page (Streamlit forgets the
# state of widgets that are not on the page being shown).
# ---------------------------------------------------------------------------

all_agents = sorted(survey[agents.USED].dropna().str.split(";").explode().unique())

DEFAULTS = {"agent": agents.FRENCH_AGENT, "zone": FRANCE, "experience": [], "roles": [], "employment": [],
            "org_sizes": []}
if "axe2_filters" not in st.session_state:
    st.session_state.axe2_filters = dict(DEFAULTS)
if "axe2_filters_version" not in st.session_state:
    st.session_state.axe2_filters_version = 0


def reset_filters() -> None:
    """Callback of the reset button: runs before the next rerun draws the widgets."""
    st.session_state.axe2_filters = dict(DEFAULTS)
    st.session_state.axe2_filters_version += 1


saved = st.session_state.axe2_filters
version = st.session_state.axe2_filters_version
with st.sidebar:
    st.header("Axis 2 filters")
    agent = st.selectbox("Highlighted agent", all_agents, index=all_agents.index(saved["agent"]),
                         key=f"axe2_agent_{version}",
                         help="Every figure colours this agent and compares it with the others.")
    zone = st.radio("Zone of the detailed views", population.ZONES, index=population.ZONES.index(saved["zone"]),
                    key=f"axe2_zone_{version}", horizontal=True,
                    help="For the market, loyalty and users views. The France / Europe comparison "
                         "always shows both zones.")
    st.divider()
    st.caption("Restrict the respondents (empty = everyone):")
    experience = st.multiselect("Professional experience", population.EXPERIENCE_LABELS,
                                default=saved["experience"], key=f"axe2_experience_{version}",
                                placeholder="All experience levels")
    roles = st.multiselect("Role", sorted(survey["RoleGroup"].dropna().unique()), default=saved["roles"],
                           key=f"axe2_roles_{version}", placeholder="All roles",
                           help="The 5 most frequent roles; the others are grouped in \"Other roles\".")
    employment = st.multiselect("Employment status", sorted(survey["EmploymentGroup"].dropna().unique()),
                                default=saved["employment"], key=f"axe2_employment_{version}",
                                placeholder="All statuses")
    org_sizes = st.multiselect("Organisation size", agents.ORG_SIZE_ORDER, default=saved["org_sizes"],
                               key=f"axe2_org_sizes_{version}", placeholder="All sizes")
    st.button("Reset filters", on_click=reset_filters)

st.session_state.axe2_filters = {"agent": agent, "zone": zone, "experience": experience, "roles": roles,
                                 "employment": employment, "org_sizes": org_sizes}

filters = {"experience": experience, "roles": roles, "employment": employment, "org_sizes": org_sizes}
data = agents.filter_respondents(survey, **filters)
filter_text = agents.describe_filters(**filters)
who_suffix = f" ({filter_text})" if filter_text else ""

counts = data.groupby("Zone")[agents.USED].count().reindex(population.ZONES).fillna(0).astype(int)
if counts.sum() == 0:
    st.warning("No respondent matches these filters. Remove a filter to continue.")
    st.stop()

st.markdown(
    f"**Respondents kept{who_suffix}** who answered the question on coding agents used: "
    f"France n = {counts[FRANCE]:,}, Western Europe n = {counts[WESTERN_EUROPE]:,} (2026 survey)."
)
if filter_text and counts[FRANCE] < population.MIN_N:
    st.warning(f"Fewer than {population.MIN_N} respondents in France with these filters: the figures are fragile.")


def show(fig: plt.Figure) -> None:
    """Display a matplotlib figure and free its memory."""
    st.pyplot(fig, width="stretch")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Key figures
# ---------------------------------------------------------------------------

k = agents.key_figures(data, agent)
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"{agent} used · France", pct(k["used_fr"], 1))
c1.caption(f"2026 · n = {k['n_used_fr']:,} respondents in France")
c2.metric(f"{agent} used · Western Europe", pct(k["used_eo"], 1))
c2.caption(f"2026 · n = {k['n_used_eo']:,} respondents in Western Europe")
ratio = "–" if pd.isna(k["ratio_used"]) else f"× {k['ratio_used']:.1f}"
c3.metric("France / Western Europe ratio", ratio)
c3.caption("share used in France ÷ share used in Western Europe")
c4.metric(f"Want to keep {agent} · France", pct(k["retention_fr"]))
c4.caption(f"among its {k['n_users_fr']:,} users in France who said what they want next")

# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

zone_is_empty = counts[zone] == 0
EMPTY_ZONE = f"No respondent in {zone} with these filters: choose the other zone or remove a filter."


def show_for_zone(make_figure) -> None:
    """Figures of the selected zone: a message instead of an empty chart when filters leave nobody."""
    if zone_is_empty:
        st.info(EMPTY_ZONE)
    else:
        show(make_figure())

tab_gap, tab_market, tab_loyalty, tab_users, tab_data = st.tabs(
    ["France or Europe?", "The market", "Loyalty", "The users", "Data and method"]
)

with tab_gap:
    st.subheader("A French specificity")
    show(agents_charts.fig_france_vs_europe(data, agent))
    common.population_caption(population.Population(
        f"respondents in France and Western Europe who answered the coding agents question{who_suffix}",
        2026, int(counts.sum())))
    st.markdown(
        "**What we see.** The share of respondents who used the agent, then the share who want to use it in the "
        "next 6 months, in France and in its neighbours. The lines give the 95% confidence interval: when they do "
        "not overlap, the gap is not due to sampling chance."
    )

with tab_market:
    st.subheader("Used in the past year, wanted for what comes next")
    show_for_zone(lambda: agents_charts.fig_used_vs_wanted(data, zone=zone, highlight=agent))
    common.population_caption(population.Population(
        f"respondents ({zone}) who answered the coding agents questions{who_suffix}", 2026,
        int(counts[zone])))
    st.markdown(
        "**How to read.** The hollow dot is the share of users in the past year, the full dot the share who want "
        "to use it in the next 6 months. An arrow to the right: the agent attracts more than it is used. To the "
        "left: it is used, but many want to stop."
    )

with tab_loyalty:
    st.subheader("Who wants to keep their agent?")
    show_for_zone(lambda: agents_charts.fig_retention(data, zone=zone, highlight=agent))
    retention = agents.retention(data)
    n_users = int(retention.loc[(retention["Zone"] == zone) & (retention["agent"] == agent), "n_users"].sum())
    common.population_caption(population.Population(
        f"{agent} users ({zone}) who said which agents they want to use next{who_suffix}",
        2026, n_users))
    st.markdown(
        "**Definition.** Among respondents who used an agent in the past year **and** answered the question "
        "\"which ones do you want to use in the next 6 months?\", the share who cite this agent again. "
        "It is Stack Overflow's \"Admired\" indicator, divided by the users."
    )

with tab_users:
    st.subheader(f"Who are the {agent} users?")
    show_for_zone(lambda: agents_charts.fig_agents_per_user(data, zone=zone, agent=agent))
    table, info = agents.companions(data, agent=agent, zone=zone)
    common.population_caption(population.Population(
        f"respondents ({zone}) who reported at least one coding agent used{who_suffix}", 2026, int(counts[zone])))
    if info["n_users"]:
        st.markdown(
            f"**Used alone or alongside others?** Of {info['n_users']:,} {agent} users ({zone}), only "
            f"{info['n_alone']:,} ({pct(info['share_alone'])}) use no other agent. "
            "The other agents they also use:"
        )
        top = table.head(6).assign(share=lambda t: t["share"].map(pct))
        st.dataframe(top.rename(columns={"agent": "Agent also used", "share": "Share of users",
                                         "n_users": "n"}), hide_index=True, width="stretch")

    st.divider()
    segment = st.selectbox("Compare France and Western Europe by", list(agents.SEGMENTS),
                           format_func=agents.SEGMENTS.get, key="axe2_segment")
    show(agents_charts.fig_share_by_segment(data, segment=segment, agent=agent))
    st.markdown(
        "**Why this view.** If the France / Europe gap only came from a difference in profiles (more architects, "
        "more freelancers in France…), it would disappear inside each group (Simpson's paradox). A gap found in "
        "every group is a **pattern**, not an accident of composition."
    )

with tab_data:
    st.subheader("The tables behind the figures")
    st.caption("Each table gives the counts and the denominator. Downloadable as CSV.")
    tables = {
        "usage_and_intent": agents.usage_and_intent(data),
        "retention": agents.retention(data),
        f"profiles_{segment}": agents.share_by_segment(data, segment, agent=agent),
        "coding_agent_adoption": agents.coding_agent_adoption(data).reset_index(),
    }
    for name, frame in tables.items():
        with st.expander(name.replace("_", " ").capitalize()):
            st.dataframe(frame, hide_index=True, width="stretch")
            st.download_button("Download as CSV", frame.to_csv(index=False).encode("utf-8"),
                               file_name=f"axe2_{name}.csv", mime="text/csv", key=f"axe2_dl_{name}")

    st.subheader("Method and limits")
    st.markdown(
        f"""
- **Questions used** (2026 survey): `{agents.USED}` (agents used in the past year),
  `{agents.WANTED}` (wanted for the next 6 months), `{agents.AI_SELECT}` (use of AI tools at work).
- **Denominator**: for each share, respondents of the zone who answered **that** question. It changes from one
  question to another and is always shown.
- **Threshold**: below {population.MIN_N} respondents, a figure is hatched or flagged as fragile (decision 0008).
- **No comparison with 2025**: the coding agents question did not exist in this form in 2025. The 2025 survey
  asked about "out-of-the-box agents" (`AIAgentExternal`) only to those who said they use AI agents, with a list
  that mixes agents and chat tools (ChatGPT, Gemini) and without Mistral Vibe. The population and the options
  differ: the comparison would be misleading.
- **Observation, not cause**: the survey shows who uses what, not why (price, language, sovereignty, employer's
  instructions). Respondents are volunteers.
"""
    )
