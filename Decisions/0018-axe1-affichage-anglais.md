# 0018. Axe 1 : la page s'affiche en anglais

- **Date** : 2026-12-01
- **Statut** : Remplacée par [0019](0019-app-entierement-en-anglais.md)
- **Auteur** : LuanaDeduit

## Contexte
La page de l'axe 1 (`pages/1_IA_generative.py`) et ses figures (`so_app/llm_charts.py`) étaient en français, comme
la plupart des pages de l'app. La page de l'axe 3 (cloud) est déjà en anglais. La porteuse de l'axe 1 souhaite que
sa page soit lisible par un public non francophone.

## Décision
Tout ce que la page de l'axe 1 affiche est en anglais : titre, filtres, chiffres clés, onglets, titres et légendes
des figures, lignes de population, méthode et limites. Les pourcentages suivent le format anglais (32.7%).
Les autres pages ne changent pas.

## Fonctionnement
- Les données gardent les libellés partagés du socle (`population.FRANCE`, `population.WESTERN_EUROPE`, tranches
  d'expérience en français) : aucun calcul ne change.
- `so_app/llm_charts.py` traduit ces libellés à l'affichage (`zone_label`, `experience_label`) et fournit le
  format anglais des nombres (`pct`, `ratio`) et la ligne de population (`population_caption`).
- La page utilise `format_func` des widgets Streamlit pour montrer les libellés anglais en gardant les valeurs
  d'origine.

## Raisons
- Garder les libellés du socle évite de toucher au code partagé et aux autres axes (décision
  [0014](0014-logique-partagee-socle.md)).
- Option écartée : traduire `population.py` et `style.py`, ce qui changerait toutes les pages.

## Conséquences
- L'app mélange deux langues (axes 1 et 3 en anglais, le reste en français). Le groupe peut décider plus tard
  d'une langue unique par une nouvelle décision.
- Le message d'erreur des données manquantes (`ui.common.missing_data_stop`), partagé, reste en français.
