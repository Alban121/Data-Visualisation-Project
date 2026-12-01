# 0010. Axe 5 (réticences envers l'IA) : indicateurs, groupes de profils et absence de comparaison 2025

- **Date** : 2026-11-28
- **Statut** : Acceptée
- **Auteur** : paulfvt

## Contexte
L'axe 5 de la décision [0005](0005-six-axes-analyse.md) étudie pourquoi certains répondants évitent l'IA. Plusieurs
choix changent les chiffres affichés : quel dénominateur, comment repérer les utilisateurs d'IA, comment regrouper les
profils pour les filtres, et si l'on compare avec 2025.

## Décision
- **Question principale** : `AIAvoid`, à **choix unique** (vérifié : aucune réponse ne contient de `;`). Les parts
  d'une zone font donc 100 %, et « N'évite pas l'IA » est traité comme une réponse parmi les autres.
- **Dénominateur** : répondants de la zone (et des filtres) qui ont répondu à `AIAvoid`.
- **Utilisateur d'IA** : a coché au moins un outil à `AISelect`. **Non-utilisateur** : a coché uniquement
  « I don't use AI tools ». Les 96 répondants (toutes zones) qui cochent à la fois un outil et « I don't use AI
  tools » sont comptés comme utilisateurs. Sans réponse à `AISelect`, le répondant sort de la vue « Réticence et usage ».
- **Écart France / Europe** : un titre n'affirme un écart que si les intervalles de confiance à 95 % (Wilson) ne se
  chevauchent pas, comme pour l'axe 2 (décision [0009](0009-axe2-definitions.md)).
- **Filtres et découpages** : expérience (tranches du socle), âge (4 groupes), statut d'emploi (salarié,
  indépendant, étudiant, autre), taille d'organisation (4 groupes), métier (8 groupes), salaire annuel en USD
  (4 tranches, valeurs entre 10 000 et 400 000 USD seulement).
- **Pas de comparaison avec 2025.**

## Fonctionnement
Calculs dans `so_app/reticences.py` (`add_profile_columns`, `reason_shares`, `ai_use_by_reason`,
`reason_share_by_profile`, `gap_is_clear`), figures dans `so_app/reticences_charts.py`, page
`pages/5_Reticences_IA.py`, brief dans [`docs/axes/axe5-reticences-ia.md`](../docs/axes/axe5-reticences-ia.md).
Tests : `tests/test_reticences.py`.

## Rubriques du cours (fichier DECISIONS.md de l'app Olist)

1. **Le message, montré en premier** (titre de la page) : « En France, on évite davantage l'IA, mais la plupart de
   ceux qui s'en méfient l'utilisent quand même ».
2. **Trois questions que le lecteur se pose** (et l'onglet qui y répond) :
   - Les répondants en France évitent-ils plus l'IA, et pourquoi ? → « France ou Europe ? ».
   - Éviter l'IA, est-ce ne pas l'utiliser ? → « Réticence et usage ».
   - Qui est le plus réticent ? → « Selon le profil ».
3. **Ce qui est mis en cache** : seulement la lecture du fichier et le filtrage France / Europe de l'Ouest
   (`ui.common.get_zoned_survey`). Les calculs de l'axe suivent les filtres et prennent quelques millisecondes.
4. **Filtres et valeurs par défaut** : zone des vues détaillées = France ; tous les filtres de profil vides,
   c'est-à-dire tout le monde. Un bouton les remet à ces valeurs (compteur dans la clé des widgets, comme dans l'app
   Olist). Les valeurs choisies sont gardées dans `st.session_state["axe5_filters"]`.
5. **Indicateurs, effectif minimal, mise en page** : 4 chiffres clés en haut (n'évite pas l'IA en France et en
   Europe de l'Ouest, première raison en France, part des réticents qui utilisent quand même l'IA), puis 4 onglets
   (France ou Europe ? / Réticence et usage / Selon le profil / Données et méthode). Effectif minimal : 30 répondants
   (décision 0008) ; en dessous, barres hachurées et mention « fragile ». La population est écrite sous chaque figure.

## Raisons
- **Choix unique** : une part par réponse qui somme à 100 % se lit sans explication, ce qui facilite la présentation.
- **Croisement avec `AISelect`** : sans lui, on lirait « 76 % évitent l'IA » comme « 76 % ne l'utilisent pas », ce
  qui est faux (68 % des réticents français l'utilisent).
- **Effet de composition vérifié** : les répondants français sont un peu plus juniors (13 % ont 0 à 2 ans
  d'expérience contre 9 % en Europe de l'Ouest ; 20 % ont 21 ans et plus contre 27 %), mais la France reste en
  dessous dans chaque tranche ; repondérée, la part française passe de 25 % à 27 % (répondants dont l'expérience est
  connue) contre 39 %. L'écart n'est donc pas un effet de profils. *(Chiffres corrigés le 2026-12-01, remarque R6.)*
- **Groupes de profils** : les catégories d'origine (36 métiers, 8 tailles d'organisation, 7 âges) donnent des
  groupes de 1 à 20 répondants en France. Regroupées, presque tous les groupes dépassent 30 répondants sans filtre.
- **Bornes du salaire** : `ConvertedCompYearly` contient des valeurs impossibles pour un salaire annuel (61 USD) ;
  les bornes 10 000–400 000 USD sont celles du cadrage ESN, pour rester cohérent.
- **Pas de 2025** : la question `AIAvoid` n'existe pas dans l'enquête 2025. `AIThreat` (« l'IA menace-t-elle votre
  emploi ? ») est une autre question : la comparer serait trompeur. Option écartée.
- **Groupes propres à l'axe** : les regroupements de métiers et de tailles de l'axe 2 sont dans `so_app/agents.py`,
  sur une autre branche ; l'axe 5 garde les siens pour ne pas dépendre d'une branche non fusionnée.

## Conséquences
- Les regroupements de profils existent en deux versions (axes 2 et 5) : à mettre en commun dans le socle par une
  nouvelle décision une fois les deux axes fusionnés.
- Avec plusieurs filtres, les effectifs tombent vite sous 30 : les chiffres restent affichés mais signalés.
- Si le seuil (0008) ou les populations (0004) changent, les chiffres du brief sont à recalculer.
