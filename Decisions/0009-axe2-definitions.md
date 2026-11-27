# 0009. Axe 2 (agents de code) : indicateurs, filtres et absence de comparaison 2025

- **Date** : 2026-11-27
- **Statut** : Acceptée
- **Auteur** : LindaMinet

## Contexte
L'axe 2 de la décision [0005](0005-six-axes-analyse.md) compare Mistral Vibe aux agents de code américains. Plusieurs
choix de calcul changent les chiffres affichés : quel dénominateur, comment mesurer la fidélité, quels filtres, et
si l'on compare avec 2025.

## Décision
- **Usage** : part des répondants de la zone ayant répondu à `AICodeAgentHaveWorkedWith` qui citent l'agent.
- **Envie** : même calcul sur `AICodeAgentWantToUseNext6Months`, avec son propre dénominateur.
- **Fidélité** : parmi les répondants qui ont utilisé l'agent **et** répondu à la question « voulu », la part qui le
  cite à nouveau (`AICodeAgentAdmired`, rapporté aux utilisateurs).
- **Écart France / Europe** : un rapport n'est écrit dans un titre que si les intervalles de confiance à 95 %
  (Wilson) ne se chevauchent pas ; sinon le titre dit « pas d'écart net ».
- **Filtres** : agent mis en avant, zone, tranche d'expérience, métier (5 groupes + autres), situation, taille
  d'organisation (4 groupes).
- **Pas de comparaison avec 2025.**

## Fonctionnement
Calculs dans `so_app/agents.py` (`usage_and_intent`, `retention`, `share_by_segment`, `companions`…), figures dans
`so_app/agents_charts.py`, page `pages/2_Agents_de_code.py`, exploration dans `notebooks/axe2_agents_de_code.ipynb`,
brief dans [`docs/axes/axe2-agents-de-code.md`](../docs/axes/axe2-agents-de-code.md). Tests : `tests/test_agents.py`.

## Raisons
- **Dénominateur par question** : 418 répondants français ont répondu sur les agents utilisés, 256 sur les agents
  voulus. Diviser par les 794 répondants français sous-estimerait toutes les parts.
- **Fidélité rapportée aux utilisateurs** : l'indicateur « Admired » brut mélange la taille de l'agent et sa
  fidélité ; rapporté aux utilisateurs, il compare des agents de tailles différentes.
- **Titre conditionné aux intervalles** : avec les filtres, les effectifs fondent ; un titre qui affirme un écart
  doit rester vrai pour toute combinaison de filtres.
- **Pas de 2025** : en 2025, la question `AIAgentExternal` n'était posée qu'aux répondants qui disaient utiliser des
  agents d'IA, avec une liste qui mélange agents et outils de chat (ChatGPT, Gemini) et sans Mistral Vibe. Comparer
  serait trompeur. Option écartée : comparer GitHub Copilot et Claude Code seuls (population différente).
- **Groupes de métiers et de tailles** : les catégories d'origine (plus de 30 métiers, 8 tailles) donnent des
  groupes de quelques répondants en France.

## Conséquences
- La fidélité de Mistral Vibe en France repose sur 30 utilisateurs, au seuil de la décision 0008 : elle est
  présentée comme une observation fragile.
- Si le seuil (0008) ou les populations (0004) changent, les chiffres du brief sont à recalculer avec le notebook.
