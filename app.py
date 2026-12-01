"""Main dashboard (home page of the Streamlit app): the message for the DINUM and the six axes.

Run with: uv run streamlit run app.py

This page only calls so_app.dashboard / so_app.dashboard_charts and shows the result.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import streamlit as st

from so_app import dashboard, dashboard_charts, population
from so_app.style import pct, ratio
from ui import common

st.set_page_config(page_title="Accueil · Développeurs en France et solutions françaises", page_icon="🇫🇷",
                   layout="wide")

try:
    survey = common.get_zoned_survey(2026)
except FileNotFoundError as error:
    common.missing_data_stop(error)

# Title = the message (decision 0003, wording of decision 0015), computed so it always matches the figures.
st.title(dashboard.message(survey))
st.caption("Pour la DINUM · Stack Overflow Developer Survey 2026 · répondants de France et d'Europe de l'Ouest "
           "(11 pays, France exclue) · volontaires d'une enquête en ligne")
st.markdown(
    "**La question de la DINUM :** les développeurs en France sont-ils prêts à adopter des solutions françaises, "
    "et où faut-il pousser ? **Réponse des données :** ils les adoptent nettement plus que leurs voisins, mais "
    "surtout en complément des solutions américaines, pas à leur place."
)
common.volunteer_note()


def show(fig: plt.Figure) -> None:
    st.pyplot(fig, width="stretch")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Key figures
# ---------------------------------------------------------------------------

gap = dashboard.france_vs_europe(survey)
together = dashboard.alongside_us(survey).set_index("solution")
cols = st.columns(len(gap))
for col, row in zip(cols, gap.itertuples()):
    col.metric(f"{row.solution} · France", pct(row.share_fr, 1),
               delta=f"× {ratio(row.ratio)} vs Europe de l'Ouest" if row.clear_gap else None,
               delta_color="off",
               help=f"{row.k_fr} répondants sur {row.n_fr} en France ; {pct(row.share_eo, 1)} en Europe de l'Ouest "
                    f"({row.k_eo} sur {row.n_eo}).")
    col.caption(f"{row.family} · avec une solution américaine : {pct(together.loc[row.solution, 'share_with_us'])}")

# ---------------------------------------------------------------------------
# The two figures behind the message
# ---------------------------------------------------------------------------

_, fig_col, _ = st.columns([1, 6, 1])  # one figure per row, readable width
with fig_col:
    st.subheader("1. Une adoption bien plus forte en France")
    show(dashboard_charts.fig_france_vs_europe(survey))
    distinct = dashboard.distinct_respondents(survey)
    common.population_caption(population.Population(
        "répondants de France et d'Europe de l'Ouest ayant répondu à au moins une des trois questions (modèles "
        f"d'IA, agents de code, cloud) : {distinct['answered_fr']} en France, {distinct['answered_eo']} en Europe "
        "de l'Ouest ; chaque part a son propre dénominateur, écrit sous la figure",
        2026, distinct["answered_fr"] + distinct["answered_eo"]))

    st.subheader("2. Mais surtout en complément des solutions américaines")
    show(dashboard_charts.fig_alongside_us(survey))
    common.population_caption(population.Population(
        "répondants en France utilisant au moins une des quatre solutions françaises ; l'effectif de chaque "
        "solution est écrit au bout de sa barre", 2026, distinct["users_fr"]))

st.markdown("\n".join(f"- {line}" for line in dashboard.summary_lines(survey)))

# ---------------------------------------------------------------------------
# Where to push: the six axes
# ---------------------------------------------------------------------------

st.divider()
st.subheader("Où pousser ? Les six axes d'analyse")
st.caption("Chaque axe a ses filtres et ses vues pour explorer vos propres questions.")
for left_axis, right_axis in zip(dashboard.AXES[0::2], dashboard.AXES[1::2]):
    c1, c2 = st.columns(2)
    for col, axis in ((c1, left_axis), (c2, right_axis)):
        with col.container(border=True):
            st.page_link(axis.page, label=f"Axe {axis.number} · {axis.title}", icon="➡️")
            st.write(axis.finding)

with st.expander("Méthode et limites"):
    st.markdown(
        f"""
- **Source** : Stack Overflow Developer Survey 2026, colonnes `LLMHaveWorkedWith`, `AICodeAgentHaveWorkedWith`,
  `CloudPlatHaveWorkedWith`. Populations de la décision 0004 (France / Europe de l'Ouest, tous statuts).
- **Dénominateur** : pour chaque part, les répondants de la zone qui ont répondu à la question de la famille.
- **Rapport France / Europe** : écrit seulement quand les intervalles de confiance à 95 % ne se chevauchent pas.
- **« Avec une solution américaine »** : l'utilisateur cite aussi au moins une solution américaine de la même famille
  (mêmes listes que les axes 1 et 3 ; agents de code : liste de la décision 0015).
- **Seuil** : sous {population.MIN_N} répondants, une barre est hachurée (décision 0008).
- **Pas de comparaison avec 2025 ici** : elle demande une harmonisation écrite des questions, qui n'existe que pour
  l'axe 4 (`docs/HARMONISATION.md`).
- **Observation, pas cause** : l'enquête montre des usages, pas leurs raisons (prix, langue, souveraineté, consigne de
  l'employeur).
"""
    )
