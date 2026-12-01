# Harmonisation des enquêtes 2025 et 2026

## Axe 4 · Écosystème Microsoft et logiciels libres

Les trois questions demandent avec quels outils les répondants ont fait un travail de développement substantiel au
cours des douze derniers mois. En 2026, la question sur les langages comporte aussi un volet sur l'IA. Seul le volet
« utilisé au cours de l'année passée » alimente la comparaison. Les fichiers de réponses et les schémas de chaque
édition sont téléchargés avec `get_data.py`. [Questions 2025](https://survey.stackoverflow.co/2025/technology) ·
[Questions 2026](https://survey.stackoverflow.co/2026/technology/data)

| Famille | Colonne d'usage 2025 | Colonne d'usage 2026 | Libellés identiques dans les deux exports |
|---|---|---|---|
| Bases de données | `DatabaseHaveWorkedWith` (QID35) | `DatabasesHaveWorkedWith` (QID37) | `Microsoft SQL Server`, `PostgreSQL`, `MariaDB` |
| Langages | `LanguageHaveWorkedWith` (QID34) | `LanguagesHaveWorkedWith` (QID36) | `C#`, `Python`, `PHP` |
| Technologies web | `WebframeHaveWorkedWith` (QID37) | `WebFrameworkHaveWorkedWith` (QID39) | `ASP.NET Core`, `Django`, `FastAPI`, `Laravel` |

Les modalités retenues sont vérifiées dans les deux CSV de réponses. La correspondance est exacte après découpage
sur `;` et suppression des espaces autour de chaque option. `ASP.NET` est une modalité distincte d'`ASP.NET Core`.
Les réponses à d'autres outils de la famille restent dans le dénominateur. Une cellule d'usage vide est exclue.

Les décisions du socle fixent les mêmes pays dans les deux éditions et incluent tous les statuts d'emploi. Le filtre
d'expérience applique les mêmes tranches à `WorkExp` dans les deux éditions. En 2025 et en 2026, le questionnaire
invite les répondants sans expérience professionnelle à laisser cette question vide. Les valeurs manquantes sont
incluses quand le filtre est vide et exclues lorsqu'une tranche est sélectionnée.
[Décision 0004](../Decisions/0004-populations-comparees.md)

Le dénominateur varie selon l'édition, la zone, la question et les filtres. Les éditions correspondent à deux
échantillons de volontaires dont la composition peut varier. Les listes complètes d'outils peuvent également varier.
Les écarts décrivent les réponses observées à chaque édition. Les co-usages sont calculés sur l'édition 2026.
