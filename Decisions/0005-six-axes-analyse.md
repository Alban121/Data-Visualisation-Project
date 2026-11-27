# 0005. Les six axes d'analyse

- **Date** : 2026-11-27
- **Statut** : Acceptée
- **Auteur** : Alban121

## Contexte
Le sujet prévoit un axe d'analyse approfondie par membre, avec ses propres filtres et vues. Le groupe compte six
membres. Les axes doivent prolonger le message du tableau de bord ([0003](0003-theme-commanditaire-message.md)) sans
se recouvrir.

## Décision
Six axes, chacun comparant la France à l'Europe de l'Ouest ([0004](0004-populations-comparees.md)) :

| # | Axe | Colonnes principales (2026) | n France 2026 | Comparaison 2025 |
|---|---|---|---|---|
| 1 | IA générative : Mistral face aux modèles américains | `LLMHaveWorkedWith`, `LLMWantToWorkWith`, `LLMAdmired` | 419 | Oui, à harmoniser |
| 2 | Agents de code : Mistral Vibe face à Copilot et Claude Code | `AICodeAgentHaveWorkedWith` | 418 | Non |
| 3 | Cloud : OVHcloud et Scaleway face aux grands fournisseurs américains | `CloudPlatHaveWorkedWith`, `CloudPlatWantToWorkWith` | 363 | Partielle (AWS, Azure, Google Cloud) |
| 4 | Écosystème Microsoft face au libre | `LanguagesHaveWorkedWith`, `DatabasesHaveWorkedWith`, `WebFrameworkHaveWorkedWith` | 371 à 515 | Oui |
| 5 | Réticences envers l'IA | `AIAvoid`, `AISelect` | 551 | Non |
| 6 | Qui choisit les solutions françaises ? | `OrgSize`, `PurchasePower`, `Industry` | 670 | Partielle |

## Fonctionnement
Chaque axe a sa page Streamlit et ses fonctions d'analyse, sans Streamlit, dans le module partagé. Chaque membre
inscrit son nom et sa branche en face de son axe dans le tableau « Équipe et axes » du README.

## Raisons
- Les axes 1 à 4 couvrent chacun une famille d'outils où l'écart entre la France et l'Europe de l'Ouest est vérifié
  (voir [`docs/proposition-sujet-dinum.md`](../docs/proposition-sujet-dinum.md)).
- L'axe 5 explique pourquoi certains répondants n'adoptent pas l'IA (en France, 18,7 % l'évitent pour des raisons
  environnementales, contre 10,2 % en Europe de l'Ouest).
- L'axe 6 aide la DINUM à savoir où pousser : quels types d'organisations et quels décideurs.
- Chaque axe repose sur au moins 363 répondants en France.

## Conséquences
- Les croisements fins (axe 6 en particulier) feront tomber certains groupes sous le seuil d'effectif minimal, qui
  reste à fixer.
- Les axes 1, 3, 4 et 6 dépendent de l'harmonisation 2025 / 2026 pour leur comparaison entre années.
