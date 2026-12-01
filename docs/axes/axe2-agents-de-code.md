# Axe 2 · Agents de code : le brief

> Porté par LindaMinet. Page : `pages/2_Agents_de_code.py`. Calculs : `so_app/agents.py`. Figures :
> `so_app/agents_charts.py`. Exploration : `notebooks/axe2_agents_de_code.ipynb`. Définitions : décision 0009.
> Chiffres : enquête Stack Overflow 2026, tous statuts d'emploi, recalculés par le code du dépôt.

## En une phrase

**En France, Mistral Vibe est 2,9 fois plus utilisé qu'en Europe de l'Ouest, et ceux qui l'ont essayé veulent
plutôt le garder : il a une place, mais en complément des agents américains, pas à leur place.**

## Ce que nous savons

- **Observation.** 12,0 % des répondants en France ont utilisé Mistral Vibe l'an dernier (n = 418), contre 4,1 % en
  Europe de l'Ouest (n = 3 311). Les intervalles de confiance à 95 % ne se chevauchent pas (9,2–15,4 % contre
  3,5–4,8 %). 17,2 % le veulent pour les 6 prochains mois en France (n = 256), contre 7,5 %.
- **Pattern.** L'écart se retrouve dans chaque tranche d'expérience (9 à 13 % en France, 3 à 5 % ailleurs), chaque
  taille d'organisation et chaque situation (salarié, indépendant, étudiant) : ce n'est pas un effet de profils.
- **Le marché bouge.** En France, GitHub Copilot passe de 58 % d'utilisateurs à 31 % qui le veulent encore, Cursor
  de 21 % à 10 %. Les agents de code ne sont pas plus répandus en France (58,5 % des répondants contre 64,4 %).
- **Observation fragile.** 70 % des utilisateurs de Mistral Vibe veulent le garder (21 sur 30), contre 47 % pour
  Copilot (69 sur 148) et 80 % pour Claude Code (128 sur 161).
- **En complément.** 9 utilisateurs sur 50 seulement n'utilisent que Mistral Vibe ; 66 % utilisent aussi Claude Code.

## Ce que nous ne savons pas

- **Pourquoi** ils le choisissent (prix, langue, souveraineté, consigne de l'employeur) : l'enquête ne le demande pas.
- **L'évolution** : la question n'existait pas sous cette forme en 2025.
- **La représentativité** : les répondants sont des volontaires d'une enquête en ligne, pas l'ensemble des
  développeurs français. La fidélité repose sur 30 utilisateurs.

## Ce que nous recommandons à la DINUM

Pousser Mistral Vibe **comme deuxième agent**, là où les agents américains déçoivent (Copilot, Cursor), plutôt que
comme remplaçant. **Pour vérifier :** dans l'enquête 2027, la part d'utilisateurs en France dépasse-t-elle 12 %, et
la fidélité se confirme-t-elle sur plus de 30 utilisateurs ?

## Les trois figures

1. **La comparaison principale** : « Mistral Vibe : 2,9 fois plus utilisé en France qu'en Europe de l'Ouest ».
2. **La nuance** (l'objection du lecteur) : l'écart tient-il dans chaque groupe ? Oui, à chaque tranche d'expérience.
3. **La forme** : utilisé l'an dernier → voulu pour la suite ; Copilot recule, Mistral Vibe avance.

## Source et méthode

Stack Overflow Developer Survey 2026, colonnes `AICodeAgentHaveWorkedWith`, `AICodeAgentWantToUseNext6Months`,
`AISelect`. France contre Europe de l'Ouest (décision 0004). Chaque part est calculée sur les répondants qui ont
répondu à la question. Sous 30 répondants, un chiffre est signalé comme fragile (décision 0008).
