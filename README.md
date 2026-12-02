# Stack Overflow Analytics App

Projet final du cours **Data Visualisation** (ECE Paris, ING4, majeure Data & IA, automne 2026) :
une application **Streamlit** qui analyse le **Stack Overflow Developer Survey 2026** pour un commanditaire du marché
français.

> L'app est complète : tableau de bord principal et six axes d'analyse. Lancement en trois commandes, juste en dessous
> ([Installation](#installation)). Architecture : [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Installation

Prérequis : [uv](https://docs.astral.sh/uv/) (il installe lui-même Python 3.13 si besoin) et Git.

```bash
git clone https://github.com/Alban121/Data-Visualisation-Project.git
cd Data-Visualisation-Project
uv sync                          # crée .venv et installe les dépendances figées dans uv.lock
uv run python get_data.py        # télécharge les enquêtes 2026 et 2025 + le questionnaire 2025 (PDF) dans data/ (~260 Mo, une seule fois)
uv run streamlit run app.py      # lance l'app sur http://localhost:8501
```

Autres commandes utiles :

```bash
uv run python get_data.py --year 2026   # seulement l'enquête 2026
uv run pytest                           # lance les tests
uv run jupyter lab                      # ouvre les notebooks d'exploration
```

Pour ajouter la comparaison historique à une installation qui ne contient que les données 2026, exécuter
`uv run python get_data.py --year 2025`.

Si un fichier d'enquête manque au lancement, l'app le télécharge elle-même (une fois par serveur, environ une
minute) : c'est ce qui la fait tourner sur Streamlit Community Cloud sans étape manuelle
([décision 0021](Decisions/0021-telechargement-auto-des-donnees.md)). `get_data.py` reste la commande conseillée en
local.

## Contexte

Après l'app Olist construite pas à pas en cours, ce projet demande de refaire la démarche de A à Z, en groupe (nous sommes six) :
s'approprier un jeu de données réel, choisir un angle et un commanditaire, puis livrer une app d'analyse interactive.
Le sujet original (en anglais) est dans [`docs/Final_Project_Stack_Overflow.pdf`](docs/Final_Project_Stack_Overflow.pdf),
et résumé en français dans [`docs/sujet.md`](docs/sujet.md).

- **Thème** : Technologies
- **Commanditaire** : la DINUM (direction interministérielle du numérique)
- **Question du commanditaire** : « Les développeurs en France sont-ils prêts à adopter des solutions françaises, et
  où faut-il pousser ? » La DINUM promeut un écosystème (Mistral, OVHcloud, Scaleway, logiciels libres) : elle veut
  savoir s'il existe en France un vivier de développeurs qui le pratique déjà
  ([décision 0017](Decisions/0017-question-commanditaire-et-role-des-axes.md)).
- **Message du tableau de bord principal** : « En France, 2,5 fois plus de Mistral et 6 fois plus d'OVHcloud qu'en
  Europe de l'Ouest, le plus souvent en complément des solutions américaines »
  ([décision 0015](Decisions/0015-tableau-de-bord-principal.md)). Mistral est utilisé avec un modèle américain par
  97 % de ses utilisateurs en France, OVHcloud avec AWS, Azure ou Google Cloud par 58 % des siens.

Sujet choisi en groupe, en présentiel, le 2026-11-27 : voir les décisions
[0003](Decisions/0003-theme-commanditaire-message.md) (thème, commanditaire, message),
[0004](Decisions/0004-populations-comparees.md) (populations) et [0005](Decisions/0005-six-axes-analyse.md) (axes), et
le dossier de vérification [`docs/proposition-sujet-dinum.md`](docs/proposition-sujet-dinum.md).

## Objectifs

- Un **tableau de bord principal** qui porte un message clair pour le commanditaire.
- **Un axe d'analyse par membre** (le sujet en prévoit cinq pour un groupe de cinq), chacun avec ses filtres et ses vues.
- La **population** affichée derrière chaque chiffre : qui, quelle année, combien de répondants.
- Les données **2026**, et en option une comparaison avec **2025** fondée sur une harmonisation explicite des questions.
- Une rigueur constante : les répondants sont des volontaires d'une enquête en ligne, pas l'ensemble des développeurs.

## Équipe et axes

Chaque membre inscrit son nom (pseudo GitHub) et sa branche en face de l'axe qu'il porte.

| Axe d'analyse | Membre | Branche |
|---|---|---|
| 1. IA générative : Mistral face aux modèles américains | LuanaDeduit | axe/ia-generative-mistral-LuanaDeduit |
| 2. Agents de code : Mistral Vibe face à Copilot et Claude Code | LindaMinet | `axe/agents-de-code-LindaMinet` |
| 3. Cloud : OVHcloud et Scaleway face aux grands fournisseurs américains | jerrywng | axe/cloud-ovh-scaleway-jerrywng |
| 4. Écosystème Microsoft face au libre | Sacha Kefif (`SachaKefif`) | `axe/microsoft-logiciels-libres-SachaKefif` |
| 5. Réticences envers l'IA | Paul FIEVET | axe/reticences-ia-paulfvt |
| 6. Qui choisit les solutions françaises ? | Alban121 | axe/qui-choisit-solutions-francaises-Alban121 |

L'axe 4 compare les langages, les bases de données et les technologies web utilisés en France et en Europe de
l'Ouest. Dans le menu Streamlit, **Axis 4 · Microsoft and open source** donne accès aux usages 2026, aux co-usages de
deux outils et à la comparaison avec 2025. Les filtres portent sur la famille de technologies et l'expérience
professionnelle. [Décision 0013](Decisions/0013-axe4-microsoft-logiciels-libres.md) ·
[Harmonisation](docs/HARMONISATION.md#axe-4--écosystème-microsoft-et-logiciels-libres) ·
[Notebook d'exploration](notebooks/axe4_microsoft_logiciels_libres.ipynb)

## Livrables

- L'application Streamlit, lançable depuis un clone neuf avec les commandes de ce README.
- La **documentation de l'architecture technique** (`docs/ARCHITECTURE.md`) : fonctionnalités, fichiers et fonctions,
  flux des données, cache et données de session.
- La **table d'harmonisation 2025 / 2026** (`docs/HARMONISATION.md`), si l'on compare les deux années.
- Les **notebooks d'exploration** partagés avec le groupe.
- Un historique Git lisible : socle commun sur `main`, puis une branche par axe.
- La **soutenance** de 20 minutes (5 min de démo, 15 min de questions).
- Bonus : l'app déployée en ligne.

## Structure

Détail des fichiers, du flux des données et du cache dans [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

```text
.
├── app.py                  # Point d'entrée : menu (st.navigation) et tableau de bord (accueil)
├── pages/                  # Une page Streamlit par axe d'analyse
├── so_app/                 # Logique d'analyse, sans Streamlit
│   ├── data.py             #   chargement des enquêtes
│   ├── population.py       #   France / Europe de l'Ouest, tranches d'expérience, seuil d'effectif
│   ├── multiselect.py      #   parts sur les questions à choix multiples
│   └── ...                 #   un module par axe
├── ui/                     # Aides Streamlit partagées (cache, légende de population)
├── tests/                  # Tests (pytest)
├── get_data.py             # Téléchargement des enquêtes 2026 et 2025 dans data/
├── data/                   # Données téléchargées, jamais commitées
├── notebooks/              # Notebooks d'exploration
├── docs/
│   ├── Final_Project_Stack_Overflow.pdf  # Sujet original (anglais)
│   ├── sujet.md            # Synthèse du sujet en français
│   ├── utilisation-agents-ia-github.md  # Guide Git, GitHub et agents IA pour débutants
│   ├── proposition-sujet-dinum.md  # Sujet retenu : chiffres vérifiés, axes, limites
│   ├── ARCHITECTURE.md     # Architecture technique
│   └── HARMONISATION.md    # Correspondances 2025 / 2026
├── Decisions/              # Décisions du projet : quoi, comment, pourquoi
├── AGENTS.md               # Règles pour les agents IA (CLAUDE.md y renvoie)
├── remarques.md            # Remarques du groupe : critiques, doutes, points à trancher
├── pyproject.toml          # Dépendances (uv)
├── uv.lock                 # Versions figées
└── README.md
```

Principe clé du sujet : **l'analyse est séparée de l'interface**. Les pages Streamlit appellent des fonctions de
`so_app/` et ne font pas de calcul elles-mêmes.

## Données

- [Stack Overflow Developer Survey 2026](https://survey.stackoverflow.co/2026) : `survey_results_public.csv` et
  `survey_results_schema.csv`, archive officielle `StackExchange/Survey` sur GitHub (dossier `packages/archive/2026`).
- Enquête 2025 (optionnelle) : même archive, dossier `packages/archive/2025`.

Les fichiers sont stockés avec Git LFS : `get_data.py` doit passer par `media.githubusercontent.com`, pas par le lien
« raw ». Les données ne sont jamais commitées dans ce dépôt.

## Utilisation de l'IA dans le projet

Le groupe a utilisé des agents IA (Claude, Copilot…) comme outils d'appui, pour trois usages :

- **Tenir le dépôt GitHub proprement** : structure des dossiers, branches, messages de commit, pull requests,
  documentation et fiches de décision mises en forme.
- **Aider à coder** : écriture et relecture du code Python et Streamlit, et des tests.
- **Explorer les données** : premières requêtes et vérifications de chiffres sur les enquêtes.

Les choix ont été faits par les membres du groupe : thème, commanditaire, message, axes d'analyse, populations
comparées et interprétation des résultats. Ils sont tracés dans [`Decisions/`](Decisions/README.md), et les règles
données aux agents sont dans [`AGENTS.md`](AGENTS.md).
