# Proposition de sujet : les développeurs en France et les technologies françaises

> **Statut : sujet retenu** en groupe, en présentiel, le 2026-11-27. Les choix sont consignés dans les décisions
> [0003](../Decisions/0003-theme-commanditaire-message.md), [0004](../Decisions/0004-populations-comparees.md) et
> [0005](../Decisions/0005-six-axes-analyse.md). Les deux autres propositions étudiées sont sur les branches
> `cadrage/sujet-esn-numeum-LindaMinet` (ESN, Numeum) et `cadrage/sujet-delegation-ia-paulfvt` (délégation à l'IA,
> France Travail).
>
> Chiffres calculés le 2026-11-27 sur les fichiers bruts de l'enquête Stack Overflow (2026 :
> `survey_results_public.csv` ; 2025 : `results.csv`), avant tout nettoyage commun. Ils seront recalculés par le socle
> commun. Les répondants sont des volontaires d'une enquête en ligne : chaque part est une part des répondants, pas
> de tous les développeurs.

## Le sujet

- **Thème** : Technologies
- **Commanditaire** : la DINUM (direction interministérielle du numérique), citée dans les exemples du sujet pour son
  catalogue de logiciels libres et ses outils d'IA pour l'administration.
- **Question du commanditaire** : « Les développeurs en France sont-ils prêts à adopter des solutions françaises et
  européennes, et où faut-il pousser ? »
- **Message du tableau de bord** : « En France, les développeurs qui ont répondu utilisent 2,5 fois plus Mistral que
  leurs voisins d'Europe de l'Ouest, et 6 fois plus OVHcloud. Mais presque toujours en complément des solutions
  américaines, pas à leur place. »

## Populations

- **France** : `Country == "France"`.
- **Europe de l'Ouest** (même liste que la proposition ESN) : Allemagne, Pays-Bas, Belgique, Royaume-Uni, Espagne,
  Italie, Suisse, Autriche, Irlande, Portugal, Luxembourg.
- Tous statuts d'emploi confondus. Les questions techniques n'ont été remplies que par une partie des répondants :
  l'effectif est donné pour chaque chiffre.

## Les vérifications faites

### Mistral (IA générative)

| Indicateur | France | Europe de l'Ouest |
|---|---|---|
| Utilisé, 2026 (`LLMHaveWorkedWith`) | **32,7 %** (n = 419) | 13,0 % (n = 3 400) |
| Utilisé, 2025 (`AIModelsHaveWorkedWith`) | **32,7 %** (n = 591) | 12,0 % (n = 4 254) |
| Voulu l'an prochain, 2026 (`LLMWantToWorkWith`) | 42,5 % (n = 294) | 19,0 % (n = 2 273) |
| Voulu l'an prochain, 2025 (`AIModelsWantToWorkWith`) | 39,3 % (n = 415) | 12,8 % (n = 3 035) |

- Le résultat se retrouve dans deux échantillons indépendants (2025 et 2026).
- **Il tient à profil égal** : à expérience et métier égaux (modèle de probabilité linéaire), l'écart reste de
  19 points. Il est présent dans chaque tranche d'expérience (28 à 36 % en France, 10 à 15 % ailleurs) et dans chaque
  métier principal (full-stack, back-end, architecte, autres).
- **C'est un complément** : 96 % des 137 utilisateurs français de Mistral utilisent aussi OpenAI, Anthropic ou
  Google ; 5 seulement n'utilisent que Mistral.
- Les modèles américains restent au même niveau qu'ailleurs : OpenAI 72 % contre 75 %, Anthropic 77 % contre 73 %.

### Cloud (`CloudPlatHaveWorkedWith`, 2026)

| Plateforme | France (n = 363) | Europe de l'Ouest (n = 3 106) |
|---|---|---|
| OVHcloud | **19,8 %** | 3,3 % |
| Scaleway | **8,8 %** | 1,4 % |
| AWS | 31,4 % | 35,3 % |
| Microsoft Azure | 16,0 % | 25,0 % |
| Google Cloud | 19,8 % | 20,3 % |
| Hetzner (allemand) | 5,2 % | 12,9 % |

- 86 répondants français utilisent OVHcloud ou Scaleway ; 58 % d'entre eux utilisent aussi AWS, Azure ou Google
  Cloud.

### Moins de Microsoft, les deux années

| Technologie | France 2026 | Europe 2026 | France 2025 | Europe 2025 |
|---|---|---|---|---|
| Microsoft Azure | 16,0 % | 25,0 % | 17,1 % | 28,0 % |
| Microsoft SQL Server | 13,2 % | 26,9 % | 19,5 % | 30,5 % |
| C# | 18,6 % | 28,0 % | 19,8 % | 28,5 % |
| PostgreSQL | 66,3 % | 58,2 % | – | – |
| PHP | 24,3 % | 19,1 % | 22,3 % | 20,4 % |

### Belgique et Suisse

La Belgique, en partie francophone, se situe entre les deux (Mistral 23 %, OVHcloud 10 %) ; la Suisse est au niveau
européen (Mistral 12 %, OVHcloud 3 %). C'est une piste pour l'un des axes, mais les effectifs sont faibles
(115 à 203 répondants).

## Les six axes envisagés

| # | Axe | Colonnes principales | n France 2026 | Comparaison 2025 |
|---|---|---|---|---|
| 1 | IA générative : Mistral face aux modèles américains | `LLMHaveWorkedWith`, `LLMWantToWorkWith`, `LLMAdmired` | 419 | Oui (à harmoniser) |
| 2 | Agents de code : Mistral Vibe (12 % contre 4 %) face à Copilot et Claude Code | `AICodeAgentHaveWorkedWith` | 418 | Non |
| 3 | Cloud : OVHcloud et Scaleway face aux trois grands américains | `CloudPlatHaveWorkedWith`, `CloudPlatWantToWorkWith` | 363 | Partielle (AWS, Azure, Google Cloud) |
| 4 | Écosystème Microsoft face au libre | `LanguagesHaveWorkedWith`, `DatabasesHaveWorkedWith`, `WebFrameworkHaveWorkedWith` | 371 à 515 | Oui |
| 5 | Réticences envers l'IA : raisons environnementales 18,7 % contre 10,2 % ; « n'évite pas l'IA » 24,0 % contre 38,7 % | `AIAvoid`, `AISelect` | 551 | Non |
| 6 | Qui choisit les solutions françaises ? | `OrgSize`, `PurchasePower`, `Industry` | 670 | Partielle |

## Limites

- Les questions techniques n'ont été remplies que par la moitié environ des répondants français (363 à 515 selon
  la question).
- La question sur l'IA change de formulation entre 2025 (« modèles ») et 2026 (« fournisseurs ») : la correspondance
  devra être écrite dans `docs/HARMONISATION.md`. OVHcloud et Scaleway n'étaient pas proposés en 2025.
- L'enquête montre des usages, pas leurs causes (prix, langue, consigne de l'employeur, conviction).
- Le secteur public est trop petit pour être isolé (21 répondants « Government » en France en 2026).

## Décisions encore à rédiger

- Harmonisation 2025 / 2026 des questions sur l'IA et le cloud.
- Seuil d'effectif minimal.
- Répartition des axes entre les membres (chacun s'inscrit dans le README).
