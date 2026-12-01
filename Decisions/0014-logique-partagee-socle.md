# 0014. La logique utilisée par plusieurs axes vit dans le socle

- **Date** : 2026-12-01
- **Statut** : Proposée
- **Auteur** : LindaMinet

## Contexte
En relisant le dépôt face au sujet (« le socle commun : données, population, **logique partagée**, tableau de
bord »), plusieurs éléments étaient recopiés d'un axe à l'autre :
- `wilson_interval` (intervalle de confiance) était écrite 4 fois (axes 1, 2, 3 et 5) ;
- le filtre générique `filter_respondents(df, selections)` 2 fois (axes 3 et 5) ;
- les 4 tailles d'organisation utilisaient les mêmes seuils sous 3 noms (« Indépendant (seul) », « Seul
  (indépendant) », « Freelance / Solo ») ;
- les couleurs des figures et le format des pourcentages 4 fois, avec deux espaces différentes avant « % » ;
- l'axe 6 importait le code de l'axe 5 (`choix.py` depuis `reticences.py`).

## Décision
- `so_app/stats.py` porte `wilson_interval` et `intervals_overlap`.
- `so_app/style.py` porte les couleurs communes et les formats `pct` (« 12 % », espace insécable fine) et `ratio`.
- `so_app/population.py` porte `ORG_SIZE_GROUPS` / `ORG_SIZE_ORDER` (libellé retenu : « Seul (indépendant) », déjà
  utilisé par deux axes) et `filter_by_selections`.
- Les axes importent ces éléments du socle. Les anciens noms restent disponibles dans chaque module d'axe (simple
  ré-export), donc aucune page ni aucun test n'a eu à changer d'appel.

## Fonctionnement
Un axe qui a besoin d'un intervalle, d'un filtre par sélection, des tailles d'organisation, d'une couleur ou d'un
format importe le socle. Un axe n'importe jamais le module d'un autre axe. Voir « Règle de partage » dans
[`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md).

## Raisons
- **Une seule définition** : corriger ou expliquer l'intervalle de confiance se fait à un seul endroit, ce que le
  jury peut demander en direct.
- **Cohérence visible** : les mêmes groupes portent le même nom sur toutes les pages, et les pourcentages ont le même
  format.
- **Indépendance des axes** : l'axe 6 ne dépend plus du code de l'axe 5.
- **Aucun chiffre ne change** : les 7 pages ont été comparées avant et après (métriques, tableaux, légendes, textes et
  valeurs des figures) ; seules différences, l'espace avant « % » et le libellé « Seul (indépendant) » de l'axe 2.
  Les 70 tests passent.
- Options écartées :
  - **Unifier aussi les groupes de métiers** : ils diffèrent vraiment d'un axe à l'autre (5 à 9 groupes) et chaque
    axe les a justifiés ; les unifier changerait leurs chiffres.
  - **Traduire les libellés de l'axe 3** : son interface est en anglais ; c'est à son responsable de la traduire.

## Conséquences
- L'axe 3 garde ses libellés anglais de tailles d'organisation et son propre format de pourcentage tant que son
  interface n'est pas traduite.
- Un nouvel élément commun à plusieurs axes est ajouté au socle, pas copié.
