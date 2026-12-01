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

st.set_page_config(page_title="Axe 5 · Réticences envers l'IA", page_icon="🤔", layout="wide")

# Title = the message of the brief; population right under it.
st.title("En France, on évite davantage l'IA, mais la plupart de ceux qui s'en méfient l'utilisent quand même")
st.caption(
    "Stack Overflow Developer Survey 2026 · répondants de France et d'Europe de l'Ouest ayant répondu à la question "
    "« Essayez-vous d'éviter les outils d'IA au travail ou à l'école ? » (AIAvoid) · volontaires d'une enquête en ligne"
)
st.markdown(
    "**Question pour la DINUM :** pour faire adopter des outils d'IA, y compris français, il faut savoir ce qui "
    "retient les développeurs. Chaque répondant a choisi **une seule** raison principale (ou « je n'évite pas "
    "l'IA »). Les chiffres suivent les filtres de gauche."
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
    st.header("Filtres de l'axe 5")
    zone = st.radio("Zone des vues détaillées", population.ZONES, index=population.ZONES.index(saved["zone"]),
                    key=f"axe5_zone_{version}", horizontal=True,
                    help="Pour les onglets « Réticence et usage » et « Selon le profil ». La comparaison "
                         "France / Europe montre toujours les deux zones.")
    st.divider()
    st.caption("Restreindre les répondants (vide = tout le monde) :")
    chosen = {}
    for dim, (_, order) in reticences.PROFILE_DIMENSIONS.items():
        chosen[dim] = st.multiselect(dim, order, default=saved[dim], key=f"axe5_{dim}_{version}",
                                     placeholder="Tout le monde")
    st.caption(f"Chaque filtre réduit l'effectif : sous {population.MIN_N} répondants, un chiffre est signalé "
               "comme fragile (décision 0008). Le filtre salaire ne garde que les répondants qui l'ont indiqué.")
    st.button("Réinitialiser les filtres", on_click=reset_filters, width="stretch")

st.session_state.axe5_filters = {"zone": zone, **chosen}

selections = {reticences.PROFILE_DIMENSIONS[dim][0]: values for dim, values in chosen.items()}
filtered = reticences.filter_respondents(survey, selections)
active = [f"{dim} : {', '.join(values)}" for dim, values in chosen.items() if values]
who_suffix = f" ({'; '.join(active)})" if active else ""

shares = reticences.reason_shares(filtered)
in_zone = filtered[filtered["Zone"] == zone]
use_table = reticences.ai_use_by_reason(in_zone)

if shares.empty or set(shares["Zone"]) != set(population.ZONES):
    st.warning("Aucun répondant d'une des deux zones avec ces filtres. Élargissez la sélection.")
    st.stop()

# ---------------------------------------------------------------------------
# Key figures
# ---------------------------------------------------------------------------

not_avoiding = shares[shares["reason"] == reticences.NOT_AVOIDING_LABEL].set_index("Zone")
top_fr = reticences.top_avoiding_reason(shares, FRANCE)
share_using, n_avoiding = reticences_charts.share_using_among_avoiding(use_table)

k1, k2, k3, k4 = st.columns(4)
k1.metric("N'évitent pas l'IA · France", pct(not_avoiding.loc[FRANCE, "share"]))
k1.caption(f"n = {not_avoiding.loc[FRANCE, 'n_answered']} répondants")
k2.metric("N'évitent pas l'IA · Europe de l'Ouest", pct(not_avoiding.loc[WESTERN_EUROPE, "share"]))
k2.caption(f"n = {not_avoiding.loc[WESTERN_EUROPE, 'n_answered']} répondants")
k3.metric("Première raison d'éviter l'IA · France", pct(top_fr["share"]))
k3.caption(top_fr["reason"])
k4.metric(f"Utilisent quand même l'IA · {zone}", pct(share_using))
k4.caption(f"parmi les {n_avoiding} répondants qui citent une réticence")

# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

tab_zone, tab_use, tab_profile, tab_method = st.tabs(
    ["France ou Europe ?", "Réticence et usage", "Selon le profil", "Données et méthode"]
)

with tab_zone:
    st.markdown("**Les répondants en France évitent-ils plus l'IA, et pour quelles raisons ?** "
                "Un titre n'affirme un écart que si les intervalles de confiance à 95 % ne se chevauchent pas.")
    fig = reticences_charts.fig_reasons_by_zone(shares)
    st.pyplot(fig)
    plt.close(fig)
    common.population_caption(population.Population(
        f"répondants de France et d'Europe de l'Ouest ayant répondu à AIAvoid{who_suffix}", 2026,
        int(shares.groupby("Zone")["n_answered"].first().sum())))

with tab_use:
    st.markdown("**Ceux qui citent une réticence utilisent-ils quand même l'IA ?** Choisir une raison d'éviter "
                "l'IA ne veut pas dire ne pas l'utiliser.")
    if use_table.empty:
        st.info("Aucun répondant avec ces filtres.")
    else:
        fig = reticences_charts.fig_ai_use_by_reason(use_table, zone)
        st.pyplot(fig)
        plt.close(fig)
        common.population_caption(population.Population(
            f"répondants ({zone}) ayant répondu à AIAvoid et à AISelect{who_suffix}", 2026,
            int(use_table["n_answered"].sum())))

with tab_profile:
    st.markdown("**Qui évite l'IA, et pour quelle raison ?** Choisissez une réponse et un découpage.")
    c1, c2 = st.columns(2)
    reason = c1.selectbox("Réponse", reticences.REASONS, key=f"axe5_reason_{version}")
    dimension = c2.selectbox("Découper selon", list(reticences.PROFILE_DIMENSIONS), key=f"axe5_dimension_{version}")
    table = reticences.reason_share_by_profile(in_zone, dimension, reason)
    if table.empty:
        st.info("Aucun répondant avec ces filtres.")
    else:
        fig = reticences_charts.fig_reason_by_profile(table, reason, dimension, zone)
        st.pyplot(fig)
        plt.close(fig)
        common.population_caption(population.Population(
            f"répondants ({zone}) ayant répondu à AIAvoid, profil « {dimension} » connu{who_suffix}", 2026,
            int(table["n_answered"].sum())))

with tab_method:
    st.markdown(
        "- **Question** : *Do you try to avoid using AI tools or agents at work or school? Select the option below "
        "that most accurately reflects your reasoning.* (AIAvoid, choix unique).\n"
        "- **Dénominateur** : répondants de la zone (et des filtres) ayant répondu à AIAvoid. Les parts d'une zone "
        "font 100 %.\n"
        "- **Utilise l'IA** : a coché au moins un outil d'IA à la question AISelect ; « n'utilise pas » = a coché "
        "uniquement « I don't use AI tools ».\n"
        "- **Seuil** : sous 30 répondants, barre hachurée et mention « fragile » (décision 0008).\n"
        "- **Pas de comparaison avec 2025** : la question n'existait pas. Définitions : décision 0010."
    )
    show = shares.assign(share=shares["share"].map(pct), ci_low=shares["ci_low"].map(pct),
                         ci_high=shares["ci_high"].map(pct))
    st.dataframe(show, hide_index=True, width="stretch")
