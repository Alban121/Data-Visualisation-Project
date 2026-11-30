"""Axis 1: generative AI. Mistral AI compared with the American model vendors.

This page only reads the filters, calls so_app.llm / so_app.llm_charts and shows the result.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from so_app import llm, llm_charts, population
from so_app.llm_charts import pct
from so_app.population import FRANCE, WESTERN_EUROPE
from ui import common

st.set_page_config(page_title="Axe 1 · IA générative", page_icon="🧠", layout="wide")

st.title("Mistral AI : 2,5 fois plus utilisé en France, mais presque toujours avec un modèle américain")
st.caption(
    "Stack Overflow Developer Survey 2026 · répondants de France et d'Europe de l'Ouest ayant répondu à la question "
    "sur les fournisseurs de modèles d'IA utilisés au travail · volontaires d'une enquête en ligne"
)
st.markdown(
    "**Question pour la DINUM :** les développeurs en France utilisent-ils un fournisseur de modèles d'IA français, "
    "ont-ils envie de continuer, et le font-ils à la place des modèles américains ou en plus ? "
    "Les chiffres ci-dessous suivent les filtres de gauche."
)
common.volunteer_note()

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
    st.header("Filtres de l'axe 1")
    vendor = st.selectbox("Fournisseur mis en avant", vendors, index=vendors.index(saved["vendor"]),
                          key=f"axe1_vendor_{version}",
                          help="Toutes les figures colorent ce fournisseur et le comparent aux autres.")
    zone = st.radio("Zone des vues détaillées", population.ZONES, index=population.ZONES.index(saved["zone"]),
                    key=f"axe1_zone_{version}", horizontal=True,
                    help="Pour le marché et la fidélité. La comparaison France / Europe montre toujours les deux zones.")
    experience = st.multiselect("Expérience professionnelle", population.EXPERIENCE_LABELS,
                                default=saved["experience"], key=f"axe1_experience_{version}",
                                placeholder="Toutes les expériences")
    st.button("Réinitialiser les filtres", on_click=reset_filters)

st.session_state.axe1_filters = {"vendor": vendor, "zone": zone, "experience": experience}

data = llm.filter_respondents(survey, experience)
who_suffix = f" (expérience : {', '.join(experience)})" if experience else ""

counts = data.groupby("Zone")[llm.USED].count().reindex(population.ZONES).fillna(0).astype(int)
if counts.sum() == 0:
    st.warning("Aucun répondant ne correspond à ces filtres. Retire un filtre pour continuer.")
    st.stop()

st.markdown(
    f"**Répondants retenus{who_suffix}** ayant répondu à la question sur les fournisseurs utilisés : "
    f"France n = {counts[FRANCE]}, Europe de l'Ouest n = {counts[WESTERN_EUROPE]} (enquête 2026)."
)
if experience and counts[FRANCE] < population.MIN_N:
    st.warning(f"Moins de {population.MIN_N} répondants en France avec ces filtres : les chiffres sont fragiles.")


def show(fig: plt.Figure) -> None:
    """Display a matplotlib figure and free its memory."""
    st.pyplot(fig, width="stretch")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Key figures
# ---------------------------------------------------------------------------

k = llm.key_figures(data, vendor)
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"{vendor} utilisé · France", pct(k["used_fr"], 1), help=f"n = {k['n_used_fr']} répondants")
c2.metric(f"{vendor} utilisé · Europe de l'Ouest", pct(k["used_eo"], 1), help=f"n = {k['n_used_eo']} répondants")
ratio = "–" if pd.isna(k["ratio_used"]) else f"× {k['ratio_used']:.1f}".replace(".", ",")
c3.metric("Rapport France / Europe", ratio,
          help="Écart net (intervalles à 95 % séparés)." if k["gap_is_clear"] else
               "Pas d'écart net : les intervalles à 95 % se chevauchent.")
c4.metric("Utilisent aussi un modèle américain · France", pct(k["with_us_fr"]),
          help=f"parmi les {k['n_users_fr']} utilisateurs de {vendor} en France")

# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

zone_is_empty = counts[zone] == 0

tab_gap, tab_market, tab_loyalty, tab_along, tab_data = st.tabs(
    ["France ou Europe ?", "Le marché", "Fidélité et attrait", "À la place ou en plus ?", "Données et méthode"]
)

with tab_gap:
    st.subheader("Une spécificité française ?")
    show(llm_charts.fig_france_vs_europe(data, vendor))
    common.population_caption(population.Population(
        f"répondants de France et d'Europe de l'Ouest ayant répondu à la question sur les fournisseurs de modèles"
        f"{who_suffix}", 2026, int(counts.sum())))
    st.markdown(
        "**Ce qu'on observe.** La part de répondants qui ont utilisé le fournisseur l'an dernier, puis celle qui "
        "veulent l'utiliser l'an prochain, en France et chez ses voisins. Les traits donnent l'intervalle de "
        "confiance à 95 % : quand ils ne se chevauchent pas, l'écart n'est pas dû au hasard de l'échantillon."
    )

with tab_market:
    st.subheader("Utilisé l'an dernier, voulu pour l'an prochain")
    if zone_is_empty:
        st.info(f"Aucun répondant en {zone} avec ces filtres.")
    else:
        show(llm_charts.fig_used_vs_wanted(data, zone=zone, highlight=vendor))
    common.population_caption(population.Population(
        f"répondants ({zone}) ayant répondu à la question sur les fournisseurs de modèles{who_suffix}", 2026,
        int(counts[zone])))
    st.markdown(
        "**Comment lire.** Rond vide : part d'utilisateurs l'an dernier. Rond plein : part qui veulent l'utiliser "
        "l'an prochain. Flèche vers la droite : le fournisseur attire plus qu'il n'est utilisé."
    )

with tab_loyalty:
    st.subheader("Ceux qui l'utilisent veulent-ils le garder ? Ceux qui ne l'utilisent pas veulent-ils l'essayer ?")
    if zone_is_empty:
        st.info(f"Aucun répondant en {zone} avec ces filtres.")
    else:
        show(llm_charts.fig_loyalty(data, zone=zone, highlight=vendor))
    loyalty = llm.loyalty(data, [vendor]).set_index("Zone")
    common.population_caption(population.Population(
        f"utilisateurs de {vendor} ({zone}) ayant aussi répondu à la question « voulu »{who_suffix}", 2026,
        int(loyalty.loc[zone, "n_users"])))
    st.markdown(
        "**Définitions.** Parmi les répondants qui ont répondu aux deux questions : la **fidélité** est la part des "
        "utilisateurs qui citent à nouveau le fournisseur pour l'an prochain (l'indicateur « Admired » de Stack "
        "Overflow, rapporté aux utilisateurs) ; l'**attrait** est la part des non-utilisateurs qui veulent l'essayer."
    )

with tab_along:
    st.subheader(f"{vendor} : à la place des modèles américains, ou en plus ?")
    show(llm_charts.fig_alongside_us(data, vendor))
    along = llm.alongside_us_vendors(data, vendor).set_index("Zone")
    common.population_caption(population.Population(
        f"utilisateurs de {vendor} en France{who_suffix}", 2026, int(along.loc[FRANCE, "n_users"])))
    st.markdown(
        "**Pourquoi c'est important pour la DINUM.** Si les utilisateurs d'un fournisseur français s'en servaient "
        "seul, il remplacerait les modèles américains. S'ils l'utilisent en plus, il les complète : la dépendance "
        "aux fournisseurs américains reste entière."
    )

with tab_data:
    st.subheader("Les tableaux derrière les figures")
    st.caption("Chaque tableau donne les effectifs et le dénominateur. Téléchargeables en CSV.")
    tables = {
        "usage_et_envie": llm.usage_and_intent(data),
        "fidelite_et_attrait": llm.loyalty(data),
        f"avec_modeles_americains_{vendor}": llm.alongside_us_vendors(data, vendor),
    }
    for name, frame in tables.items():
        with st.expander(name.replace("_", " ").capitalize()):
            st.dataframe(frame, hide_index=True, width="stretch")
            st.download_button("Télécharger en CSV", frame.to_csv(index=False).encode("utf-8"),
                               file_name=f"axe1_{name}.csv", mime="text/csv", key=f"axe1_dl_{name}")

    st.subheader("Méthode et limites")
    st.markdown(
        f"""
- **Question utilisée** (enquête 2026) : « Quels fournisseurs de modèles d'IA avez-vous utilisés au travail
  l'an dernier ? Lesquels voulez-vous utiliser l'an prochain ? » Colonnes `{llm.USED}`, `{llm.WANTED}` et
  `{llm.ADMIRED}` (intersection des deux, publiée par Stack Overflow).
- **Dénominateur** : pour chaque part, les répondants de la zone qui ont répondu à **cette** question. Il change
  d'une question à l'autre et il est toujours affiché.
- **Fournisseurs américains** : {", ".join(llm.US_VENDORS)}.
- **Seuil** : sous {population.MIN_N} répondants, un chiffre est hachuré ou signalé comme fragile (décision 0008).
- **Pas de comparaison avec 2025** dans cette version : elle demande une harmonisation des listes de réponses
  écrite dans `docs/HARMONISATION.md` (décision 0010).
- **Observation, pas cause** : l'enquête montre qui utilise quoi, pas pourquoi (prix, langue, souveraineté,
  consigne de l'employeur). Les répondants sont des volontaires, pas l'ensemble des développeurs.
"""
    )
