# 0019. Toute l'app est en anglais

- **Date** : 2026-12-01
- **Statut** : Acceptée
- **Auteur** : Alban121

## Contexte
L'app mélange deux langues : les pages des axes 1 et 3 sont en anglais, l'accueil et les autres pages en français.
La décision [0018](0018-axe1-affichage-anglais.md) ne traitait que la page de l'axe 1 et laissait au groupe le choix
d'une langue unique.

## Décision
Tout ce que l'app affiche est en anglais : accueil, six pages d'axe, figures, filtres, lignes de population,
avertissement « volontaires », messages d'erreur. Elle remplace la décision 0018, qui ne portait que sur l'axe 1.

## Fonctionnement
- Les libellés partagés (zones, tranches d'expérience, tailles d'organisation, format des pourcentages) sont
  traduits une seule fois dans le socle (`so_app/population.py`, `so_app/style.py`), puis repris par tous les axes.
- Les copies propres à un axe pour l'affichage en anglais (`pct` et `ratio` de `so_app/llm_charts.py`, `pct` et
  tailles d'organisation de `so_app/cloud.py` et `so_app/cloud_charts.py`) disparaissent au profit du socle
  (décision [0014](0014-logique-partagee-socle.md)).
- Les calculs ne changent pas : seuls les libellés affichés changent.
- Les documents du dépôt (README, décisions, architecture, remarques) restent en français, comme le veut `AGENTS.md`.

## Raisons
- Une seule langue rend l'app cohérente pour le jury et pour un lecteur non francophone.
- Traduire une fois dans le socle évite que chaque axe garde sa propre version des libellés et des formats.
- Option écartée : garder une langue par page. Le lecteur changerait de langue en passant d'un axe à l'autre.

## Conséquences
- Chaque responsable d'axe traduit sa page et ses figures, ou donne son accord pour qu'un autre membre le fasse.
- Les tests qui vérifient des libellés français sont mis à jour avec la traduction.
