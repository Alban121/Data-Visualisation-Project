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

st.set_page_config(page_title="Axe 2 · Agents de code", page_icon="🤖", layout="wide")

# Title = the message of the brief (as in the course's Olist app); population right under it.
st.title("Mistral Vibe : 2,9 fois plus utilisé en France, mais en complément des agents américains")
st.caption(
    "Stack Overflow Developer Survey 2026 · répondants de France et d'Europe de l'Ouest ayant répondu à la question "
    "sur les agents de code · volontaires d'une enquête en ligne"
)
st.markdown(
    "**Question pour la DINUM :** les développeurs en France ont-ils une place pour un agent de code français, "
    "et chez qui pousser ? Mistral Vibe est comparé aux agents américains (Claude Code, GitHub Copilot, Cursor, "
    "OpenAI Codex…). Les chiffres ci-dessous suivent les filtres de gauche."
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
    st.header("Filtres de l'axe 2")
    agent = st.selectbox("Agent mis en avant", all_agents, index=all_agents.index(saved["agent"]),
                         key=f"axe2_agent_{version}",
                         help="Toutes les figures colorent cet agent et le comparent aux autres.")
    zone = st.radio("Zone des vues détaillées", population.ZONES, index=population.ZONES.index(saved["zone"]),
                    key=f"axe2_zone_{version}", horizontal=True,
                    help="Pour le marché, la fidélité et les utilisateurs. La comparaison France / Europe "
                         "montre toujours les deux zones.")
    st.divider()
    st.caption("Restreindre les répondants (vide = tout le monde) :")
    experience = st.multiselect("Expérience professionnelle", population.EXPERIENCE_LABELS,
                                default=saved["experience"], key=f"axe2_experience_{version}",
                                placeholder="Toutes les expériences")
    roles = st.multiselect("Métier", sorted(survey["RoleGroup"].dropna().unique()), default=saved["roles"],
                           key=f"axe2_roles_{version}", placeholder="Tous les métiers",
                           help="Les 5 métiers les plus fréquents ; les autres sont regroupés dans « Autres métiers ».")
    employment = st.multiselect("Situation", sorted(survey["EmploymentGroup"].dropna().unique()),
                                default=saved["employment"], key=f"axe2_employment_{version}",
                                placeholder="Toutes les situations")
    org_sizes = st.multiselect("Taille de l'organisation", agents.ORG_SIZE_ORDER, default=saved["org_sizes"],
                               key=f"axe2_org_sizes_{version}", placeholder="Toutes les tailles")
    st.button("Réinitialiser les filtres", on_click=reset_filters)

st.session_state.axe2_filters = {"agent": agent, "zone": zone, "experience": experience, "roles": roles,
                                 "employment": employment, "org_sizes": org_sizes}

filters = {"experience": experience, "roles": roles, "employment": employment, "org_sizes": org_sizes}
data = agents.filter_respondents(survey, **filters)
filter_text = agents.describe_filters(**filters)
who_suffix = f" ({filter_text})" if filter_text else ""

counts = data.groupby("Zone")[agents.USED].count().reindex(population.ZONES).fillna(0).astype(int)
if counts.sum() == 0:
    st.warning("Aucun répondant ne correspond à ces filtres. Retire un filtre pour continuer.")
    st.stop()

st.markdown(
    f"**Répondants retenus{who_suffix}** ayant répondu à la question sur les agents de code utilisés : "
    f"France n = {counts[FRANCE]}, Europe de l'Ouest n = {counts[WESTERN_EUROPE]} (enquête 2026)."
)
if filter_text and counts[FRANCE] < population.MIN_N:
    st.warning(f"Moins de {population.MIN_N} répondants en France avec ces filtres : les chiffres sont fragiles.")


def show(fig: plt.Figure) -> None:
    """Display a matplotlib figure and free its memory."""
    st.pyplot(fig, width="stretch")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Key figures
# ---------------------------------------------------------------------------

k = agents.key_figures(data, agent)
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"{agent} utilisé · France", pct(k["used_fr"], 1), help=f"n = {k['n_used_fr']} répondants")
c2.metric(f"{agent} utilisé · Europe de l'Ouest", pct(k["used_eo"], 1), help=f"n = {k['n_used_eo']} répondants")
ratio = "–" if pd.isna(k["ratio_used"]) else f"× {k['ratio_used']:.1f}".replace(".", ",")
c3.metric("Rapport France / Europe", ratio)
c4.metric(f"Veulent garder {agent} · France", pct(k["retention_fr"]),
          help=f"parmi ses {k['n_users_fr']} utilisateurs qui ont dit ce qu'ils voulaient pour la suite")

# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

zone_is_empty = counts[zone] == 0
EMPTY_ZONE = f"Aucun répondant en {zone} avec ces filtres : choisis l'autre zone ou retire un filtre."


def show_for_zone(make_figure) -> None:
    """Figures of the selected zone: a message instead of an empty chart when filters leave nobody."""
    if zone_is_empty:
        st.info(EMPTY_ZONE)
    else:
        show(make_figure())

tab_gap, tab_market, tab_loyalty, tab_users, tab_data = st.tabs(
    ["France ou Europe ?", "Le marché", "La fidélité", "Les utilisateurs", "Données et méthode"]
)

with tab_gap:
    st.subheader("Une spécificité française")
    show(agents_charts.fig_france_vs_europe(data, agent))
    common.population_caption(population.Population(
        f"répondants de France et d'Europe de l'Ouest ayant répondu à la question sur les agents de code{who_suffix}",
        2026, int(counts.sum())))
    st.markdown(
        "**Ce qu'on observe.** La part de répondants qui ont utilisé l'agent, puis celle qui veulent l'utiliser "
        "dans les 6 prochains mois, en France et chez ses voisins. Les traits donnent l'intervalle de confiance "
        "à 95 % : quand ils ne se chevauchent pas, l'écart n'est pas dû au hasard de l'échantillon."
    )

with tab_market:
    st.subheader("Utilisé l'an dernier, voulu pour la suite")
    show_for_zone(lambda: agents_charts.fig_used_vs_wanted(data, zone=zone, highlight=agent))
    common.population_caption(population.Population(
        f"répondants ({zone}) ayant répondu aux questions sur les agents de code{who_suffix}", 2026,
        int(counts[zone])))
    st.markdown(
        "**Comment lire.** Le rond vide est la part d'utilisateurs l'an dernier, le rond plein la part qui veulent "
        "l'utiliser dans les 6 prochains mois. Une flèche vers la droite : l'agent attire plus qu'il n'est utilisé. "
        "Vers la gauche : il est utilisé mais beaucoup veulent s'en passer."
    )

with tab_loyalty:
    st.subheader("Qui veut garder son agent ?")
    show_for_zone(lambda: agents_charts.fig_retention(data, zone=zone, highlight=agent))
    retention = agents.retention(data)
    n_users = int(retention.loc[(retention["Zone"] == zone) & (retention["agent"] == agent), "n_users"].sum())
    common.population_caption(population.Population(
        f"utilisateurs de {agent} ({zone}) ayant dit quels agents ils veulent utiliser ensuite{who_suffix}",
        2026, n_users))
    st.markdown(
        "**Définition.** Parmi les répondants qui ont utilisé un agent l'an dernier **et** répondu à la question "
        "« lesquels voulez-vous utiliser dans les 6 prochains mois ? », la part qui cite à nouveau cet agent. "
        "C'est l'indicateur « Admired » de Stack Overflow, rapporté aux utilisateurs."
    )

with tab_users:
    st.subheader(f"Qui sont les utilisateurs de {agent} ?")
    show_for_zone(lambda: agents_charts.fig_agents_per_user(data, zone=zone, agent=agent))
    table, info = agents.companions(data, agent=agent, zone=zone)
    common.population_caption(population.Population(
        f"répondants ({zone}) ayant déclaré au moins un agent de code utilisé{who_suffix}", 2026, int(counts[zone])))
    if info["n_users"]:
        st.markdown(
            f"**Utilisé seul ou en complément ?** Sur {info['n_users']} utilisateurs de {agent} ({zone}), "
            f"{info['n_alone']} seulement ({pct(info['share_alone'])}) n'utilisent aucun autre agent. "
            "Les autres agents qu'ils utilisent aussi :"
        )
        top = table.head(6).assign(share=lambda t: t["share"].map(pct))
        st.dataframe(top.rename(columns={"agent": "Agent aussi utilisé", "share": "Part des utilisateurs",
                                         "n_users": "n"}), hide_index=True, width="stretch")

    st.divider()
    segment = st.selectbox("Comparer France et Europe de l'Ouest selon", list(agents.SEGMENTS),
                           format_func=agents.SEGMENTS.get, key="axe2_segment")
    show(agents_charts.fig_share_by_segment(data, segment=segment, agent=agent))
    st.markdown(
        "**Pourquoi cette vue.** Si l'écart France / Europe venait seulement d'une différence de profils (plus "
        "d'architectes, plus d'indépendants en France…), il disparaîtrait à l'intérieur de chaque groupe "
        "(paradoxe de Simpson). Un écart qui se retrouve dans chaque groupe est un **pattern**, pas un hasard de "
        "composition."
    )

with tab_data:
    st.subheader("Les tableaux derrière les figures")
    st.caption("Chaque tableau donne les effectifs et le dénominateur. Téléchargeables en CSV.")
    tables = {
        "usage_et_envie": agents.usage_and_intent(data),
        "fidelite": agents.retention(data),
        f"profils_{segment}": agents.share_by_segment(data, segment, agent=agent),
        "adoption_agents_de_code": agents.coding_agent_adoption(data).reset_index(),
    }
    for name, frame in tables.items():
        with st.expander(name.replace("_", " ").capitalize()):
            st.dataframe(frame, hide_index=True, width="stretch")
            st.download_button("Télécharger en CSV", frame.to_csv(index=False).encode("utf-8"),
                               file_name=f"axe2_{name}.csv", mime="text/csv", key=f"axe2_dl_{name}")

    st.subheader("Méthode et limites")
    st.markdown(
        f"""
- **Questions utilisées** (enquête 2026) : `{agents.USED}` (agents utilisés l'an dernier),
  `{agents.WANTED}` (voulus dans les 6 prochains mois), `{agents.AI_SELECT}` (usage d'outils d'IA au travail).
- **Dénominateur** : pour chaque part, les répondants de la zone qui ont répondu à **cette** question. Il change
  d'une question à l'autre et il est toujours affiché.
- **Seuil** : sous {population.MIN_N} répondants, un chiffre est hachuré ou signalé comme fragile (décision 0008).
- **Pas de comparaison avec 2025** : la question sur les agents de code n'existait pas sous cette forme en 2025.
  L'enquête 2025 demandait les « agents prêts à l'emploi » (`AIAgentExternal`) seulement à ceux qui disaient
  utiliser des agents d'IA, avec une liste qui mélange agents et outils de chat (ChatGPT, Gemini) et sans
  Mistral Vibe. La population et les choix ne sont pas les mêmes : la comparaison serait trompeuse.
- **Observation, pas cause** : l'enquête montre qui utilise quoi, pas pourquoi (prix, langue, souveraineté,
  consigne de l'employeur). Les répondants sont des volontaires.
"""
    )
