# Proposition de sujet : le métier de développeur, redécoupé par l'IA

> **Statut : proposition à discuter, non validée.** Proposée par paulfvt le 2026-11-27, en alternative au cadrage
> ESN / Numeum de la branche `cadrage/sujet-esn-numeum-LindaMinet`. Aucune décision n'est écrite dans `Decisions/` :
> elle le sera seulement si le groupe valide ce sujet.
>
> Chiffres calculés le 2026-11-27 sur les fichiers bruts de l'enquête 2026 (`survey_results_public.csv`, 30 903
> répondants) et 2025 (`results.csv`), sans nettoyage commun. Ils seront recalculés une fois le socle en place.

## Pour les agents IA qui lisent ce document

Ce document sert à **évaluer le sujet avant de le valider**. Sois critique, pas complaisant. En particulier :

1. Vérifie que le message tient sur les données : recalcule les chiffres avec le code de la section
   « Reproduire les chiffres », et signale tout écart.
2. Cherche les failles de population : qui a répondu, qui manque, quels biais (voir « Limites connues »).
3. Juge si les six axes sont vraiment distincts et si chacun répond à une question utile pour le commanditaire.
4. Compare honnêtement avec le sujet ESN / Numeum (section dédiée) : ne défends pas ce sujet par principe.
5. Rappelle les exigences du sujet officiel (`docs/sujet.md`) que cette proposition remplit mal.
6. Distingue ce qui est vérifié de ce qui est supposé, et dis ce que tu n'as pas pu vérifier.

## Le sujet

- **Thème** : Travail.
- **Commanditaire** : France Travail. L'organisme rédige les fiches métiers (référentiel ROME) et oriente les
  demandeurs d'emploi et les reconversions vers les métiers du numérique. Il a besoin de savoir à quoi ressemble le
  métier de développeur *aujourd'hui*.
- **Question du commanditaire** : « Quelles tâches du métier de développeur sont déjà confiées à l'IA, lesquelles
  restent humaines, et quelles compétences faut-il donc former ? »
- **Idée originale** : l'enquête 2026 pose deux questions avec **la même liste de tâches** :
  - `RoleFunctions` (QID17) : *« In a typical week, which of the following activities are part of your work? »*
  - `KnowAgentDelegate` (QID91) : *« For each job function, which tasks have you delegated to an AI tool or agent in
    the last 30 days? »*

  En les croisant, on obtient, tâche par tâche, la part des développeurs qui font cette tâche **et** l'ont déléguée
  à une IA. C'est une carte du métier, pas une simple mesure d'usage de l'IA.

## Message proposé pour le tableau de bord principal

> Parmi les répondants en France qui écrivent du code dans leur travail, 67 % ont délégué une partie de cette tâche à
> une IA au cours des 30 derniers jours (n = 494). Ils sont 58 % pour les tests et le débogage, mais 30 % pour les
> décisions d'architecture, 9 % pour le déploiement et 7 % pour la coordination entre équipes. Le métier glisse de la
> production vers la décision et la vérification. L'Europe de l'Ouest montre le même gradient.

## Population

- **Base** : répondants qui ont répondu à la fois à `RoleFunctions` et à `KnowAgentDelegate`.
- **Pour une tâche T** : dénominateur = ceux qui déclarent faire T (`RoleFunctions` contient T) ; numérateur = parmi
  eux, ceux qui déclarent avoir délégué T (`KnowAgentDelegate` contient T).
- **France** : `Country == "France"`.
- **Europe de l'Ouest** (comparaison) : Germany, Netherlands, Belgium, United Kingdom of Great Britain and Northern
  Ireland, Spain, Italy, Switzerland, Austria, Ireland, Portugal, Luxembourg. Même liste que le cadrage ESN, pour
  rester cohérent.
- Les répondants sont des **volontaires** : toutes les parts sont des parts de répondants, pas de tous les
  développeurs.

## Chiffres clés (2026)

### Effectifs

- 794 répondants en France (1 409 en 2025), 6 783 en Europe de l'Ouest (France comprise).
- `KnowAgentDelegate` renseignée par 13 756 répondants au total, dont 525 en France.
- En France, 23 % de ceux qui ont répondu à `KnowAgentDelegate` n'ont délégué aucune tâche (« None of the above »).

### Part de ceux qui font la tâche et l'ont déléguée à une IA (30 derniers jours)

| Tâche | France (n qui font la tâche) | Europe de l'Ouest (n) |
|---|---|---|
| Writing, editing, or generating code | **67 %** (494) | 73 % (3 906) |
| Writing or maintaining tests | 58 % (306) | 64 % (2 487) |
| Debugging or troubleshooting | 58 % (461) | 62 % (3 758) |
| Writing or updating documentation | 51 % (340) | 55 % (2 744) |
| Reviewing code, pull requests, or technical changes | 43 % (372) | 49 % (3 070) |
| Making technical design or architecture decisions | 30 % (380) | 28 % (3 030) |
| Deploying or releasing software | **9 %** (303) | 11 % (2 450) |
| Coordinating work across teams or functions | **7 %** (164) | 9 % (1 349) |

Aucun test statistique n'a encore été fait. Les écarts France / Europe de l'Ouest sont faibles (2 à 6 points) : le
message porte sur le **gradient entre tâches**, commun aux deux zones, pas sur une spécificité française.

### Autres chiffres utiles (monde entier, sauf mention)

- Erreurs d'IA qui coûtent le plus de temps (`Disruption`, choix multiples, 13 648 répondants) : « Plausible but wrong
  code » 9 452 mentions, « Hard-to-review generated code » 7 403, « Missing context » 6 724.
- Vérification avant usage (`AIWorkNext`) : « Run it locally » 10 067 mentions, « Use as-is » 1 265.
- Démotivation (`JobSatComplacent`) : en France, 11 % des 319 répondants citent « AI automating the challenging parts
  of my job » comme cause principale (environ 35 personnes : effectif faible).
- Apprentissage de l'IA (`LearnAI`, posée à tous) : environ 79 % des répondants disent s'être formés à l'IA dans
  l'année, seul ou au travail.

## Qui a répondu à `KnowAgentDelegate` ? (point de vigilance principal)

Vérifié sur les données :

- La question **n'est pas réservée aux utilisateurs d'IA** : 1 873 répondants qui déclarent « I don't use AI tools »
  y ont répondu (53 % d'entre eux ont coché « None of the above »).
- Elle est surtout renseignée par les **actifs** : 54 % des salariés (10 975 / 20 259) et 51 % des indépendants y
  ont répondu, contre 11 % des étudiants et 5 % des sans-emploi.
- C'est la question QID91, en fin de questionnaire : une partie de la non-réponse est probablement de l'**abandon en
  cours d'enquête**. Ceux qui vont jusqu'au bout sont peut-être plus engagés, et plus utilisateurs d'IA, que la
  moyenne. Ce biais n'est pas mesuré.
- Les répondants ayant déjà utilisé un agent de code (`AICodeAgentHaveWorkedWith` renseigné) répondent beaucoup plus
  à `KnowAgentDelegate` (9 615 sur 11 739) que les autres (4 141 sur 19 164). Signal à creuser : la population de la
  question penche vers les utilisateurs avancés.

**Non vérifié** : la logique d'affichage exacte du questionnaire (conditions de filtrage). À contrôler dans le PDF du
questionnaire de l'archive officielle avant de valider le sujet.

## Axes d'analyse candidats (six, un par membre)

| # | Axe | Question pour France Travail | Colonnes principales | Effectifs |
|---|---|---|---|---|
| 1 | Carte du métier | Quelles tâches sont déléguées, lesquelles restent humaines ? | `RoleFunctions`, `KnowAgentDelegate` | FR 164–494 par tâche ; EUO 1 349–3 906 |
| 2 | Qui délègue | La délégation dépend-elle de l'expérience, du statut, de la taille d'entreprise ? | `WorkExp`, `ICorPM`, `OrgSize`, `Industry` | à calculer ; croisements fins sous 30 en France |
| 3 | Les juniors | Les tâches confiées aux débutants (tests, doc) sont-elles les plus déléguées ? Le premier échelon est-il fragilisé ? | `WorkExp`, `YearsCode`, axe 1 | trop faible en France : à mener à l'échelle de l'Europe de l'Ouest |
| 4 | Le coût de l'IA | Quelles erreurs font perdre du temps, comment les développeurs vérifient-ils ? | `Disruption`, `AIWorkNext`, `AITrust` | FR ~450–500 |
| 5 | Les nouvelles compétences | Que faut-il former : gestion du contexte, vérification, apprentissage de l'IA ? | `ContextWork`, `LearnAI`, `LearnAIHow` | FR 434–794 |
| 6 | Le vécu au travail | La délégation change-t-elle ce qui facilite ou complique le travail, et la motivation ? | `JobEase`, `JobDifficulty`, `JobSatComplacent`, `JobSat` | FR 319–678 |

Risques sur les axes, à discuter :

- Les axes 1 et 3 se recouvrent : l'axe 3 n'a de sens que s'il apporte une conclusion propre sur les juniors.
- Les axes 4 et 5 sont proches du thème IA ; le jury pourrait demander en quoi le sujet reste « Travail ». Réponse
  proposée : on parle du contenu du métier et des compétences, pas de l'outil.
- Une corrélation dans l'axe 6 (délégation / satisfaction) ne dit rien de la causalité.

## Comparaison 2025

**Pas possible pour le cœur du sujet** : `RoleFunctions` et `KnowAgentDelegate` n'existent pas dans l'enquête 2025.
Les seules colonnes communes aux deux années sont : `AIComplex`, `AISelect`, `Age`, `ConvertedCompYearly`, `Country`,
`Currency`, `Employment`, `EmploymentAddl`, `ICorPM`, `Industry`, `JobSat`, `LearnCode`, `OrgSize`, `ResponseId`,
`SOAccount`, `WorkExp`, `YearsCode` (et les modalités de `AISelect` ont changé). Une comparaison de contexte reste
possible, par exemple `AIComplex` (modalités identiques) : en France, la part qui juge l'IA bonne sur les tâches
complexes passe de 30 % (n = 1 052) à 58 % (n = 436). Effet de composition non vérifié.

## Comparaison avec le sujet ESN / Numeum

Faits vérifiés, pour que le groupe décide en connaissance de cause :

| Critère | ESN / Numeum | Délégation / France Travail |
|---|---|---|
| Effectif du message principal en France | 92 salariés d'ESN vs 468 | 164 à 494 selon la tâche |
| Résultat qui distingue la France de l'Europe | Oui (écart absent en Europe de l'Ouest) | Non : gradient commun |
| Comparaison 2025 du cœur du sujet | Impossible : la modalité « IT services, consulting… » n'existe pas dans `Industry` 2025 (la plus proche, « Computer Systems Design and Services », n'est pas équivalente) | Impossible : questions nouvelles en 2026 |
| Originalité | Thème attendu (le sujet cite Numeum) | Croisement de deux questions que peu de groupes exploiteront |
| Question déjà validée en équipe | Oui, le 2026-11-27 | Non |

Le sujet ESN a un vrai atout que celui-ci n'a pas : un résultat **spécifiquement français**. Celui-ci a des effectifs
plus solides et un angle plus original, mais son message vaut pour toute l'Europe de l'Ouest.

## Limites connues

- L'enquête mesure des **déclarations** : « a délégué la tâche » veut dire au moins une fois en 30 jours, pas « l'IA
  fait cette tâche ». Formulation prudente obligatoire dans l'app.
- Biais d'abandon en fin de questionnaire (voir plus haut), probablement en faveur des utilisateurs d'IA.
- Colonnes à choix multiples : une personne compte dans plusieurs tâches, les parts ne somment pas à 100 %.
- Le croisement repose sur des intitulés identiques : vérifié, `RoleFunctions` et `KnowAgentDelegate` utilisent
  exactement la même liste de modalités. Mais rien n'empêche un répondant de déclarer avoir délégué une tâche qu'il ne
  coche pas dans `RoleFunctions` : ces cas sortent du dénominateur, leur volume n'est pas encore mesuré.
- Aucun test statistique ni intervalle de confiance calculé pour l'instant.

## Questions ouvertes avant validation

1. La question QID91 était-elle filtrée (logique d'affichage) ? À vérifier dans le questionnaire officiel.
2. Le gradient tient-il à expérience et rôle égaux (axe 2), ou vient-il de la composition de l'échantillon ?
3. France Travail est-il le meilleur commanditaire, ou Numeum peut-il porter ce sujet (ce qui éviterait de remettre
   en cause le choix du commanditaire fait en équipe) ?
4. Quel seuil d'effectif minimal pour afficher un chiffre ?
5. Ce sujet est-il assez « Travail » aux yeux du jury, ou risque-t-il d'être lu comme un sujet « IA » ?

## Reproduire les chiffres

Données téléchargées depuis `media.githubusercontent.com` (archive `StackExchange/Survey`, dossier
`packages/archive/2026`), jamais commitées. Python 3.10+, pandas 2.x.

```python
import pandas as pd

df = pd.read_csv("data/survey_results_public.csv", low_memory=False)
WEST_EU = ["Germany", "Netherlands", "Belgium", "United Kingdom of Great Britain and Northern Ireland",
           "Spain", "Italy", "Switzerland", "Austria", "Ireland", "Portugal", "Luxembourg"]

# Base: answered both questions
base = df[df["KnowAgentDelegate"].notna() & df["RoleFunctions"].notna()]

def delegation_share(data: pd.DataFrame, task: str) -> tuple[float, int]:
    """Share of respondents doing `task` who delegated it to AI, and the denominator."""
    doers = data[data["RoleFunctions"].str.contains(task, regex=False)]
    share = doers["KnowAgentDelegate"].str.contains(task, regex=False).mean()
    return share, len(doers)

for zone, mask in [("France", base["Country"] == "France"), ("West EU", base["Country"].isin(WEST_EU))]:
    share, n = delegation_share(base[mask], "Writing, editing, or generating code")
    print(f"{zone}: {share:.0%} (n={n})")
```

Attention : `str.contains` sur un intitulé peut matcher un intitulé plus long qui le contient. Pour le code final,
découper avec `str.split(";")` et comparer des modalités exactes.
