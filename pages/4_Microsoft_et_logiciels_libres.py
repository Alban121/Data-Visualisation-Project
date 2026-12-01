"""Axis 4 Streamlit page. Calculations and figures live in so_app."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from so_app import microsoft, microsoft_charts, population
from ui import common

st.set_page_config(page_title="Axe 4 · Microsoft et logiciels libres", layout="wide")
st.title("Écosystème Microsoft et logiciels libres")
st.write(
    "Pour la DINUM, les usages déclarés donnent une idée du vivier de compétences autour des logiciels libres "
    "qu'elle accompagne. Comparez les outils cités en France et dans les onze autres pays d'Europe de l'Ouest."
)
common.volunteer_note()

DEFAULT_FILTERS = {
    "family": next(iter(microsoft.FAMILIES)), "bands": [], "alternatives": {}, "history_zone": population.FRANCE,
}
if "axe4_filters" not in st.session_state:
    st.session_state.axe4_filters = DEFAULT_FILTERS.copy()
if "axe4_filters_version" not in st.session_state:
    st.session_state.axe4_filters_version = 0


def reset_filters() -> None:
    st.session_state.axe4_filters = DEFAULT_FILTERS.copy()
    st.session_state.axe4_filters_version += 1


def filtered_survey(year: int, bands: list[str]) -> pd.DataFrame:
    survey = common.get_zoned_survey(year, microsoft.survey_columns(year))
    return microsoft.filter_experience(survey, bands)


saved = st.session_state.axe4_filters
version = st.session_state.axe4_filters_version
family_names = list(microsoft.FAMILIES)

with st.sidebar:
    st.header("Filtres de l'axe 4")
    family_name = st.selectbox(
        "Famille de technologies", family_names, index=family_names.index(saved["family"]),
        key=f"axe4_family_{version}",
    )
    bands = st.multiselect(
        "Expérience professionnelle", population.EXPERIENCE_LABELS, default=saved["bands"],
        placeholder="Toutes les expériences", key=f"axe4_bands_{version}",
        help="Sans sélection, les répondants dont l'expérience est inconnue sont inclus.",
    )
    st.button("Réinitialiser les filtres", on_click=reset_filters, width="stretch")

try:
    survey_2026 = filtered_survey(2026, bands)
except FileNotFoundError as error:
    common.missing_data_stop(error)

family = microsoft.FAMILIES[family_name]
profile = f"expérience {' ou '.join(bands)}" if bands else "tous profils d'expérience"


def show_figure(table: pd.DataFrame, group: str) -> None:
    if table["n_answered"].any():
        fig = microsoft_charts.share_bars(table, group)
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.info("Aucune réponse à cette question avec les filtres choisis.")

    for row in table.drop_duplicates(["Zone", "year"]).itertuples(index=False):
        who = f"{row.Zone}, {profile}, ayant déclaré un usage dans la famille « {family_name} »"
        if row.n_answered:
            common.population_caption(population.Population(who, row.year, row.n_answered))
        else:
            st.caption(f"{row.Zone}, enquête {row.year}, {profile} · n = 0 réponse à la question d'usage.")


tab_usage, tab_pairs, tab_history = st.tabs(["Usages en 2026", "Co-usages en 2026", "Comparaison 2025–2026"])

with tab_usage:
    if family_name == DEFAULT_FILTERS["family"] and not bands:
        st.subheader("En France, SQL Server est moins cité et PostgreSQL davantage")
    else:
        st.subheader("Quels outils sont cités dans chaque zone ?")
    st.caption("Les répondants pouvaient sélectionner plusieurs outils.")
    show_figure(microsoft.usage_shares(survey_2026, family, 2026), "Zone")

with tab_pairs:
    st.subheader("Les deux outils sont-ils cités par les mêmes personnes ?")
    alternative = st.selectbox(
        f"Outil à comparer avec {family.microsoft}", family.open_source,
        index=family.open_source.index(saved["alternatives"].get(family_name, family.open_source[0])),
        key=f"axe4_alternative_{family_name}_{version}",
    )
    st.caption("« Uniquement » s'entend parmi les deux outils sélectionnés. Les deux usages peuvent relever de projets différents.")
    show_figure(microsoft.co_usage_shares(survey_2026, family, alternative, 2026), "Zone")

with tab_history:
    st.subheader("Les parts d'usage diffèrent-elles entre les deux éditions ?")
    history_zone = st.radio(
        "Zone comparée entre les deux années", population.ZONES,
        index=population.ZONES.index(saved["history_zone"]), horizontal=True, key=f"axe4_history_zone_{version}",
    )
    try:
        survey_2025 = filtered_survey(2025, bands)
    except FileNotFoundError:
        st.info("Téléchargez l'enquête 2025 pour afficher la comparaison.")
        st.code("uv run python get_data.py --year 2025", language="bash")
    else:
        comparisons = pd.concat(
            [microsoft.usage_shares(survey, family, year) for year, survey in ((2025, survey_2025), (2026, survey_2026))],
            ignore_index=True,
        )
        st.caption("Chaque édition interroge un échantillon de volontaires. Les parts comparent ces deux échantillons.")
        show_figure(comparisons.loc[comparisons["Zone"].eq(history_zone)], "year")

st.session_state.axe4_filters = {
    "family": family_name, "bands": bands, "alternatives": {**saved["alternatives"], family_name: alternative},
    "history_zone": history_zone,
}

with st.expander("Données et méthode"):
    st.markdown(
        "- Les données proviennent du Stack Overflow Developer Survey, éditions 2025 et 2026.\n"
        "- Les parts portent sur les répondants qui ont déclaré au moins un outil utilisé dans la famille choisie, "
        "quel que soit l'outil.\n"
        "- C# et ASP.NET Core représentent l'écosystème Microsoft dans cette sélection. "
        "ASP.NET Core et les implémentations de référence de C# sont aussi open source.\n"
        f"- Sous {population.MIN_N} répondants, les barres sont hachurées et les chiffres signalés comme fragiles.\n"
        "- Les colonnes et modalités harmonisées sont détaillées dans `docs/HARMONISATION.md`."
    )
