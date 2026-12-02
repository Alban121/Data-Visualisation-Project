"""Entry point of the Streamlit app: the navigation menu and the home page (main dashboard).

Run with: uv run streamlit run app.py

The menu is built with st.navigation (decision 0020), so its labels are English titles and not the names of
the files in pages/. The home page only calls so_app.dashboard / so_app.dashboard_charts and shows the result.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import streamlit as st

from so_app import dashboard, dashboard_charts, population
from so_app.style import pct, ratio
from ui import common

st.set_page_config(page_title="Developers in France and French solutions", page_icon="🇫🇷", layout="wide")


def show(fig: plt.Figure) -> None:
    """Display a matplotlib figure and free its memory."""
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def home() -> None:
    """Home page: the message for the DINUM, the figures behind it and the six axes."""
    try:
        survey = common.get_zoned_survey(2026)
    except FileNotFoundError as error:
        common.missing_data_stop(error)

    # Title = the message (decision 0003, wording of decision 0015), computed so it always matches the figures.
    st.title(dashboard.message(survey))
    st.caption("For the DINUM · Stack Overflow Developer Survey 2026 · respondents in France and Western Europe "
               "(11 countries, France excluded) · volunteers of an online survey")
    st.markdown(
        "**The DINUM's question:** are developers in France ready to adopt French solutions, and where should it "
        "push? **What the data says:** they use them far more than their neighbours, but mostly alongside American "
        "solutions."
    )
    common.volunteer_note()

    # ---------------------------------------------------------------------------
    # Key figures
    # ---------------------------------------------------------------------------

    gap = dashboard.france_vs_europe(survey)
    together = dashboard.alongside_us(survey).set_index("solution")
    cols = st.columns(len(gap))
    for col, row in zip(cols, gap.itertuples()):
        col.metric(f"{row.solution} · France", pct(row.share_fr, 1),
                   delta=f"× {ratio(row.ratio)} vs Western Europe" if row.clear_gap else None,
                   delta_color="off",
                   help=f"{row.k_fr} of {row.n_fr:,} respondents in France; {pct(row.share_eo, 1)} in Western Europe "
                        f"({row.k_eo} of {row.n_eo:,}).")
        # Population under every number (rigour requirement 1 of the brief): visible, not only in the tooltip.
        col.caption(f"{row.family} · 2026 · n = {row.n_fr:,} in France, {row.n_eo:,} in Western Europe "
                    f"(answered the question) · with an American solution: "
                    f"{pct(together.loc[row.solution, 'share_with_us'])} of {together.loc[row.solution, 'n_users']} "
                    "users in France")

    # ---------------------------------------------------------------------------
    # The two figures behind the message
    # ---------------------------------------------------------------------------

    _, fig_col, _ = st.columns([1, 6, 1])  # one figure per row, readable width
    with fig_col:
        st.subheader("1. Much higher adoption in France")
        show(dashboard_charts.fig_france_vs_europe(survey))
        distinct = dashboard.distinct_respondents(survey)
        common.population_caption(population.Population(
            "respondents in France and Western Europe who answered at least one of the three questions (AI models, "
            f"coding agents, cloud): {distinct['answered_fr']:,} in France, {distinct['answered_eo']:,} in Western "
            "Europe; each share has its own denominator, written under the figure",
            2026, distinct["answered_fr"] + distinct["answered_eo"]))

        st.subheader("2. But mostly alongside American solutions")
        show(dashboard_charts.fig_alongside_us(survey))
        common.population_caption(population.Population(
            "respondents in France using at least one of the four French solutions; the count of each solution is "
            "written at the end of its bar", 2026, distinct["users_fr"]))

    st.markdown("\n".join(f"- {line}" for line in dashboard.summary_lines(survey)))

    # ---------------------------------------------------------------------------
    # Where to push: the six axes
    # ---------------------------------------------------------------------------

    st.divider()
    st.subheader("Where to push? The six analysis axes")
    st.caption("Each axis has its own filters and views to explore your own questions.")
    for left_axis, right_axis in zip(dashboard.AXES[0::2], dashboard.AXES[1::2]):
        c1, c2 = st.columns(2)
        for col, axis in ((c1, left_axis), (c2, right_axis)):
            with col.container(border=True):
                st.page_link(axis.page, label=f"Axis {axis.number} · {axis.title}", icon="➡️")
                st.write(axis.finding)

    with st.expander("Method and limits"):
        st.markdown(
            f"""
    - **Source**: Stack Overflow Developer Survey 2026, columns `LLMHaveWorkedWith`, `AICodeAgentHaveWorkedWith`,
      `CloudPlatHaveWorkedWith`. Populations of decision 0004 (France / Western Europe, all employment statuses).
    - **Denominator**: for each share, respondents of the zone who answered the question of the family.
    - **France / Western Europe ratio**: written only when the 95% confidence intervals do not overlap.
    - **"With an American solution"**: the user also cites at least one American solution of the same family
      (same lists as axes 1 and 3; coding agents: list of decision 0015).
    - **Threshold**: below {population.MIN_N} respondents, a bar is hatched (decision 0008).
    - **No comparison with 2025 here**: it requires a written harmonisation of the questions, which only exists for
      axis 4 (`docs/HARMONISATION.md`).
    - **Observation, not cause**: the survey shows uses, not their reasons (price, language, sovereignty, employer's
      choice).
    """
        )


# ---------------------------------------------------------------------------
# Navigation menu: English titles, same files and same order as the six axes of the dashboard.
# ---------------------------------------------------------------------------

menu = [st.Page(home, title="Home", icon="🏠", default=True)]
menu += [st.Page(axis.page, title=f"Axis {axis.number} · {axis.title}") for axis in dashboard.AXES]
st.navigation(menu).run()
