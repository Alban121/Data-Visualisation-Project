"""Main dashboard (home page of the Streamlit app).

Run with: uv run streamlit run app.py

First version from the common core: it shows the message of decision 0003 and the two figures it
rests on. The final design of the dashboard is still to be built by the group.
"""

from __future__ import annotations

import streamlit as st

from so_app import multiselect, population
from so_app.population import FRANCE, WESTERN_EUROPE
from ui import common

st.set_page_config(page_title="Développeurs en France et solutions françaises", page_icon="🇫🇷", layout="wide")

st.title("Les développeurs en France sont-ils prêts à adopter des solutions françaises ?")
st.markdown(
    "**Pour la DINUM.** En France, les développeurs qui ont répondu utilisent 2,5 fois plus Mistral que leurs "
    "voisins d'Europe de l'Ouest, et 6 fois plus OVHcloud. Mais presque toujours en complément des solutions "
    "américaines, pas à leur place."
)
common.volunteer_note()

HEADLINES = [
    ("Mistral AI", "LLMHaveWorkedWith", "fournisseurs de modèles d'IA utilisés au travail"),
    ("OVHcloud", "CloudPlatHaveWorkedWith", "plateformes cloud utilisées"),
]

try:
    survey = common.get_zoned_survey(2026, tuple(column for _, column, _ in HEADLINES))
except FileNotFoundError as error:
    common.missing_data_stop(error)

for option, column, question in HEADLINES:
    shares = multiselect.share_selecting(survey, column, by="Zone")
    row = shares[shares["option"] == option].set_index("Zone")
    st.subheader(f"{option} : {question}")
    cols = st.columns(len(population.ZONES))
    for col, zone in zip(cols, population.ZONES):
        n_answered = int(shares.loc[shares["Zone"] == zone, "n_answered"].iloc[0])
        share = row["share"].get(zone, 0.0)
        col.metric(zone, f"{share:.1%}".replace(".", ","))
        col.caption(population.Population(f"répondants ({zone}) ayant répondu à la question", 2026, n_answered).caption())
    fr, eo = row["share"].get(FRANCE, 0.0), row["share"].get(WESTERN_EUROPE, 0.0)
    if eo:
        st.markdown(f"Rapport France / Europe de l'Ouest : **× {fr / eo:.1f}**".replace(".", ","))

st.divider()
st.markdown("Les axes d'analyse sont dans le menu de gauche, une page par axe.")
