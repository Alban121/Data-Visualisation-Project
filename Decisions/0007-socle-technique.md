# 0007. Socle technique : outils, structure des fichiers et cache

- **Date** : 2026-11-27
- **Statut** : Acceptée
- **Auteur** : LindaMinet

## Contexte
Le sujet impose une app Streamlit lançable depuis un clone neuf, l'analyse séparée de l'interface et une
architecture documentée (fonctionnalités, fichiers, flux, cache, session). Aucun code n'existait encore sur `main`.

## Décision
- Dépendances gérées avec **uv** (`pyproject.toml` + `uv.lock`), Python 3.13, comme dans le kit du cours.
- Bibliothèques : **pandas** pour les calculs, **matplotlib** pour les figures, **Streamlit** pour l'interface,
  **pytest** pour les tests.
- Trois zones de code : `so_app/` (analyse, sans Streamlit), `ui/` (aides Streamlit partagées), `app.py` + `pages/`
  (une page par axe).
- Le fichier brut est mis en cache avec `@st.cache_data` ; les filtres vivent dans `st.session_state`.

## Fonctionnement
Voir [`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md). Chaque axe ajoute `so_app/<axe>.py` (calculs),
éventuellement `so_app/<axe>_charts.py` (figures) et `pages/N_<Axe>.py` (page), puis complète le tableau « Axes »
de l'architecture.

## Raisons
- **uv et Python 3.13** : ce sont les outils du cours ; tout le monde les a déjà installés.
- **matplotlib** plutôt que Plotly : c'est la bibliothèque enseignée, et les « 5 gestes » du cours (titre qui affirme,
  gris pour le contexte, annotation, désencombrement, légende de source) s'y appliquent directement. Option écartée :
  Plotly, plus interactif mais non vu en cours, et une dépendance de plus à expliquer au jury.
- **`ui/` séparé de `so_app/`** : garantit qu'aucune fonction d'analyse n'importe Streamlit, ce que le jury vérifie.
- **Cache du fichier brut seulement** : la lecture du CSV est la seule opération lente.

## Conséquences
- Toute nouvelle dépendance passe par `uv add` et met le README à jour.
- Un membre qui préfère une autre bibliothèque de graphiques pour son axe doit le proposer par une nouvelle décision.
