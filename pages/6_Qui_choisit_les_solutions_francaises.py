"""Axis 6: who chooses French solutions? Role in tool purchases, organisation size, sector, experience.

This page only reads the filters, calls so_app.choix / so_app.choix_charts and shows the result.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import streamlit as st

from so_app import choix, choix_charts, population
from so_app.population import FRANCE, WESTERN_EUROPE
from so_app.reticences_charts import pct
from ui import common

st.set_page_config(page_title="Axe 6 · Qui choisit les solutions françaises ?", page_icon="🇫🇷", layout="wide")

st.title("L'avance française se retrouve dans tous les profils, et elle est la plus forte chez ceux qui décident des achats d'outils")
st.caption(
    "Stack Overflow Developer Survey 2026 · répondants de France et d'Europe de l'Ouest ayant répondu à au moins une "
    "des questions sur les modèles d'IA, le cloud ou les agents de code · volontaires d'une enquête en ligne"
)
st.markdown(
    "**Question pour la DINUM :** où pousser les solutions françaises (Mistral AI, OVHcloud, Scaleway, "
    "Mistral Vibe) ? Cette page regarde **qui** les utilise déjà : selon son rôle dans le choix des outils, la taille "
    "de son organisation, son secteur et son expérience. Les chiffres suivent les filtres de gauche."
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
    st.header("Filtres de l'axe 6")
    indicator = st.selectbox("Solution suivie", choix.INDICATORS,
                             index=choix.INDICATORS.index(saved["indicator"]), key=f"axe6_indicator_{version}",
                             help="« Au moins une solution française » : Mistral AI, OVHcloud, Scaleway ou "
                                  "Mistral Vibe.")
    zone = st.radio("Zone de la vue « Quelle solution ? »", population.ZONES,
                    index=population.ZONES.index(saved["zone"]), key=f"axe6_zone_{version}", horizontal=True)
    st.divider()
    st.caption("Restreindre les répondants (vide = tout le monde) :")
    chosen = {}
    for dim, (_, order) in choix.PROFILE_DIMENSIONS.items():
        chosen[dim] = st.multiselect(dim, order, default=saved[dim], key=f"axe6_{dim}_{version}",
                                     placeholder="Tout le monde")
    st.caption(f"Chaque filtre réduit l'effectif : sous {population.MIN_N} répondants, un chiffre est signalé "
               "comme fragile (décision 0008).")
    st.button("Réinitialiser les filtres", on_click=reset_filters, width="stretch")

st.session_state.axe6_filters = {"zone": zone, "indicator": indicator, **chosen}

selections = {choix.PROFILE_DIMENSIONS[dim][0]: values for dim, values in chosen.items()}
filtered = choix.filter_respondents(survey, selections)
active = [f"{dim} : {', '.join(values)}" for dim, values in chosen.items() if values]
who_suffix = f" ({'; '.join(active)})" if active else ""

overall = choix.share_by_zone(filtered, indicator).set_index("Zone")
if (overall["n_answered"] == 0).any():
    st.warning("Aucun répondant d'une des deux zones avec ces filtres. Élargissez la sélection.")
    st.stop()

# ---------------------------------------------------------------------------
# Key figures
# ---------------------------------------------------------------------------

roles = choix.share_by_group(filtered, "Rôle dans le choix des outils", indicator)
fr_roles = roles[roles["Zone"] == FRANCE].set_index("group")

k1, k2, k3, k4 = st.columns(4)
k1.metric("France", pct(overall.loc[FRANCE, "share"]), help=indicator)
k1.caption(f"{indicator} · n = {overall.loc[FRANCE, 'n_answered']} répondants")
k2.metric("Europe de l'Ouest", pct(overall.loc[WESTERN_EUROPE, "share"]), help=indicator)
k2.caption(f"{indicator} · n = {overall.loc[WESTERN_EUROPE, 'n_answered']} répondants")
for col, role in [(k3, choix.DECIDES), (k4, choix.INFLUENCES)]:
    if role in fr_roles.index:
        col.metric(f"France · {role}", pct(fr_roles.loc[role, "share"]))
        col.caption(f"{indicator} · n = {fr_roles.loc[role, 'n_answered']} répondants"
                    + ("" if fr_roles.loc[role, "reliable"] else " (fragile)"))

# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

tab_role, tab_profile, tab_solution, tab_method = st.tabs(
    ["Qui décide ?", "Selon l'organisation", "Quelle solution ?", "Données et méthode"]
)

with tab_role:
    st.markdown("**Ceux qui choisissent les outils utilisent-ils davantage les solutions françaises ?** "
                "Chaque répondant est rangé dans le rôle le plus élevé qu'il a coché à la question PurchasePower. "
                "Un titre n'affirme un écart que si les intervalles de confiance à 95 % ne se chevauchent pas.")
    fig = choix_charts.fig_share_by_group(roles, "Rôle dans le choix des outils", indicator)
    st.pyplot(fig)
    plt.close(fig)
    common.population_caption(population.Population(
        f"répondants de France et d'Europe de l'Ouest ayant répondu à PurchasePower et à au moins une des trois questions{who_suffix}", 2026,
        int(roles["n_answered"].sum())))
    with st.expander("Est-ce seulement un effet de la taille de l'organisation ? (France)"):
        st.markdown("Les indépendants décident seuls de leurs outils. On compare donc les décideurs aux autres "
                    "**à taille d'organisation égale**.")
        check = choix.deciders_vs_others(filtered[filtered["Zone"] == FRANCE], indicator)
        st.dataframe(check.assign(share_deciders=check["share_deciders"].map(pct),
                                  share_others=check["share_others"].map(pct))
                     .rename(columns={"OrgSizeGroup": "Taille", "share_deciders": "Décideurs",
                                      "share_others": "Autres", "n_deciders": "n décideurs", "n_others": "n autres"}),
                     hide_index=True, width="stretch")
        common.population_caption(population.Population(
            f"répondants en France ayant répondu à PurchasePower et OrgSize{who_suffix}", 2026,
            int(check["n_deciders"].sum() + check["n_others"].sum())))

with tab_profile:
    st.markdown("**Dans quels types d'organisations les solutions françaises sont-elles utilisées ?**")
    dimension = st.selectbox("Découper selon", [d for d in choix.PROFILE_DIMENSIONS if d != "Rôle dans le choix des outils"],
                             key=f"axe6_dimension_{version}")
    table = choix.share_by_group(filtered, dimension, indicator)
    if table.empty:
        st.info("Aucun répondant avec ces filtres.")
    else:
        fig = choix_charts.fig_share_by_group(table, dimension, indicator)
        st.pyplot(fig)
        plt.close(fig)
        common.population_caption(population.Population(
            f"répondants de France et d'Europe de l'Ouest, profil « {dimension} » connu{who_suffix}", 2026,
            int(table["n_answered"].sum())))

with tab_solution:
    st.markdown(f"**Quelle solution française, et chez qui ?** ({zone})")
    dimension2 = st.selectbox("Découper selon", list(choix.PROFILE_DIMENSIONS), key=f"axe6_dimension2_{version}")
    table2 = choix.solutions_by_group(filtered[filtered["Zone"] == zone], dimension2)
    if table2.empty:
        st.info("Aucun répondant avec ces filtres.")
    else:
        fig = choix_charts.fig_solutions_by_group(table2, dimension2, zone)
        st.pyplot(fig)
        plt.close(fig)
        n_any = int(filtered[(filtered["Zone"] == zone) & filtered[choix.ANY_FRENCH].notna()
                             & filtered[choix.PROFILE_DIMENSIONS[dimension2][0]].notna()].shape[0])
        common.population_caption(population.Population(
            f"répondants ({zone}) ayant répondu à au moins une des trois questions, profil « {dimension2} » "
            f"connu{who_suffix}", 2026, n_any))

with tab_method:
    st.markdown(
        "- **Solutions françaises suivies** (décision 0004) : Mistral AI (LLMHaveWorkedWith), OVHcloud et Scaleway "
        "(CloudPlatHaveWorkedWith), Mistral Vibe (AICodeAgentHaveWorkedWith). « A utilisé » = l'a coché dans "
        "l'année écoulée.\n"
        "- **Dénominateurs** : pour une solution, les répondants qui ont répondu à sa question ; pour « au moins une "
        "solution française », ceux qui ont répondu à au moins une des trois questions.\n"
        "- **Rôle dans le choix des outils** (PurchasePower, choix multiple) : rôle le plus élevé coché, dans "
        "l'ordre décide ou gère le budget > évalue ou recommande > donne son avis > aucun rôle.\n"
        "- **Secteur** : 24 secteurs regroupés en 5 ; le secteur public seul (Government) ne compte que 21 "
        "répondants en France, il est regroupé avec la recherche et l'enseignement.\n"
        "- **Seuil** : sous 30 répondants, barre hachurée et mention « fragile » (décision 0008).\n"
        "- **Pas de comparaison avec 2025** : PurchasePower n'existe pas en 2025 (PurchaseInfluence pose une autre "
        "question) et Mistral Vibe n'y figure pas. Définitions : décision 0012."
    )
    st.dataframe(roles.assign(share=roles["share"].map(pct), ci_low=roles["ci_low"].map(pct),
                              ci_high=roles["ci_high"].map(pct)), hide_index=True, width="stretch")
