# 0012. Axe 6 (qui choisit les solutions françaises ?) : indicateur, rôles d'achat, groupes et absence de 2025

- **Date** : 2026-12-01
- **Statut** : Acceptée
- **Auteur** : Alban121

## Contexte
L'axe 6 de la décision [0005](0005-six-axes-analyse.md) doit aider la DINUM à savoir **où pousser** : quels profils
et quelles organisations utilisent déjà les solutions françaises. Plusieurs choix changent les chiffres : ce qu'on
appelle « utiliser une solution française », le dénominateur, comment lire la question à choix multiple sur le rôle
dans les achats, et comment regrouper les tailles et les secteurs pour garder des effectifs suffisants en France.

## Décision
- **Solutions suivies** (celles de la décision [0004](0004-populations-comparees.md)) : Mistral AI
  (`LLMHaveWorkedWith`), OVHcloud et Scaleway (`CloudPlatHaveWorkedWith`), Mistral Vibe (`AICodeAgentHaveWorkedWith`).
- **Indicateur principal** : « au moins une solution française » = a coché au moins une des quatre.
- **Dénominateurs** : pour une solution, les répondants qui ont répondu à **sa** question ; pour l'indicateur
  principal, ceux qui ont répondu à **au moins une** des trois questions (France : 556, Europe de l'Ouest : 4 399).
- **Rôle dans le choix des outils** (`PurchasePower`, choix multiple) : chaque répondant est rangé dans le **rôle le
  plus élevé** qu'il a coché : décide ou gère le budget > évalue ou recommande > donne son avis > aucun rôle
  (« I use tools selected by others » seul ou « I do not have a role… »).
- **Groupes** : taille d'organisation en 4 groupes (comme l'axe 5), secteur en 5 groupes (éditeur de logiciels ; ESN
  et services informatiques ; public, recherche, enseignement ; banque, finance, assurance ; autres), expérience en
  tranches du socle. « I don't know » en taille est traité comme inconnu.
- **Écart entre groupes** : un titre n'affirme un écart que si les intervalles de Wilson à 95 % ne se chevauchent
  pas (comme les axes 2 et 5).
- **Contrôle de composition** : un tableau compare décideurs et autres **à taille d'organisation égale**.
- **Pas de comparaison avec 2025.**

## Fonctionnement
Calculs dans `so_app/choix.py` (`add_profile_columns`, `purchase_role`, `share_by_zone`, `share_by_group`,
`solutions_by_group`, `deciders_vs_others`), figures dans `so_app/choix_charts.py`, page
`pages/6_Qui_choisit_les_solutions_francaises.py`, tests `tests/test_choix.py`. `filter_respondents` et
`wilson_interval` sont repris de `so_app/reticences.py` (axe 5, déjà sur `main`) pour ne pas les dupliquer.

## Rubriques du cours

1. **Le message, montré en premier** (titre de la page) : « L'avance française se retrouve dans tous les profils, et
   elle est la plus forte chez ceux qui décident des achats d'outils ».
2. **Trois questions du lecteur** et l'onglet qui y répond :
   - Ceux qui choisissent les outils utilisent-ils plus les solutions françaises ? → « Qui décide ? ».
   - Dans quelles organisations (taille, secteur) et à quelle expérience ? → « Selon l'organisation ».
   - Quelle solution, chez qui ? → « Quelle solution ? ».
3. **Cache** : seulement la lecture et le filtrage des zones (`ui.common.get_zoned_survey`) ; les calculs de l'axe
   suivent les filtres et prennent quelques millisecondes.
4. **Filtres et valeurs par défaut** : solution = « au moins une solution française », zone de la vue par solution =
   France, filtres de profil vides (tout le monde). Bouton de remise à zéro (compteur dans la clé des widgets).
   Valeurs gardées dans `st.session_state["axe6_filters"]`.
5. **Mise en page** : 4 chiffres clés, puis 4 onglets (Qui décide ? / Selon l'organisation / Quelle solution ? /
   Données et méthode). Sous 30 répondants (décision 0008) : barres hachurées et mention « fragile ».

## Chiffres vérifiés (2026, sans filtre)
- Au moins une solution française : France **36 %** (n = 556), Europe de l'Ouest **13 %** (n = 4 399).
- En France, selon le rôle : décide ou gère le budget **49 %** (n = 91), évalue **35 %** (n = 171), donne son avis
  **27 %** (n = 122), aucun rôle 34 % (n = 93). L'écart décideurs / « donne son avis » est net (IC 39-60 % contre
  20-36 %). Chez les décideurs, la solution la plus utilisée est OVHcloud (40 %).
- Selon la taille, le secteur ou l'expérience : **pas d'écart net** en France (de 28 % à 46 %), mais la France est
  2 à 3,5 fois au-dessus de l'Europe de l'Ouest dans **chaque** groupe.

## Raisons
- **Indicateur « au moins une »** : avec 50 à 137 utilisateurs par solution en France, chaque solution seule donne
  des groupes fragiles dès qu'on découpe ; l'union garde des effectifs au-dessus de 30 dans tous les groupes.
- **Rôle le plus élevé** : la question est à choix multiple (25 combinaisons en France) ; garder le rôle le plus élevé
  donne des groupes exclusifs, lisibles, et répond à la question de la DINUM (qui décide ?).
- **Secteur public regroupé** : `Government` ne compte que 21 répondants en France (remarque R1). Seul, il serait
  toujours fragile ; regroupé avec la recherche et l'enseignement, il atteint 56.
- **Pas de 2025** : `PurchasePower` n'existe pas en 2025 (`PurchaseInfluence` pose une autre question, sur
  l'influence et non sur le rôle), et Mistral Vibe n'est pas dans l'enquête 2025. Comparer serait trompeur.

## Limites dites dans l'app
- L'avance des décideurs vient surtout des **indépendants et des organisations de moins de 100 salariés** (51-54 %
  contre 27-33 %). Dans les organisations de 1 000 salariés et plus, il n'y a que 7 décideurs en France : on ne peut
  rien conclure. Ce contrôle est affiché dans l'onglet « Qui décide ? ».
- Usage déclaré, pas décision d'achat : un décideur qui utilise OVHcloud ne l'a pas forcément choisi.

## Conséquences
- Les regroupements de tailles existent maintenant dans les axes 5 et 6 : à mettre en commun dans le socle par une
  nouvelle décision après la fusion de tous les axes.
- Si la liste des solutions (0004) ou le seuil (0008) changent, les chiffres ci-dessus sont à recalculer.
