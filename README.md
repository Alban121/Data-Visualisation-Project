# Stack Overflow Analytics App

Projet final du cours **Data Visualisation** (ECE Paris, ING4, majeure Data & IA, automne 2026) :
une application **Streamlit** qui analyse le **Stack Overflow Developer Survey 2026** pour un commanditaire du marché
français.

> 🚧 Projet en cours de cadrage. Les sections marquées *À compléter* seront remplies au fil du projet.

## Contexte

Après l'app Olist construite pas à pas en cours, ce projet demande de refaire la démarche de A à Z, en groupe (nous sommes six) :
s'approprier un jeu de données réel, choisir un angle et un commanditaire, puis livrer une app d'analyse interactive.
Le sujet original (en anglais) est dans [`docs/Final_Project_Stack_Overflow.pdf`](docs/Final_Project_Stack_Overflow.pdf),
et résumé en français dans [`docs/sujet.md`](docs/sujet.md).

Nouveau sur Git, GitHub ou les agents IA ? Commence par le guide
[Utilisation des agents IA dans GitHub](docs/utilisation-agents-ia-github.md).

- **Thème** : *À compléter* (IA, Travail, Salaires ou Technologies)
- **Commanditaire** : *À compléter*
- **Message du tableau de bord principal** : *À compléter*

## Objectifs

- Un **tableau de bord principal** qui porte un message clair pour le commanditaire.
- **Un axe d'analyse par membre** (le sujet en prévoit cinq pour un groupe de cinq), chacun avec ses filtres et ses vues.
- La **population** affichée derrière chaque chiffre : qui, quelle année, combien de répondants.
- Les données **2026**, et en option une comparaison avec **2025** fondée sur une harmonisation explicite des questions.
- Une rigueur constante : les répondants sont des volontaires d'une enquête en ligne, pas l'ensemble des développeurs.

## Équipe et axes

| Membre | Axe d'analyse | Branche |
|---|---|---|
| *À compléter* | *À compléter* | *À compléter* |
| *À compléter* | *À compléter* | *À compléter* |
| *À compléter* | *À compléter* | *À compléter* |
| *À compléter* | *À compléter* | *À compléter* |
| *À compléter* | *À compléter* | *À compléter* |
| *À compléter* | *À compléter* | *À compléter* |

## Livrables

- L'application Streamlit, lançable depuis un clone neuf avec les commandes de ce README.
- La **documentation de l'architecture technique** (`docs/ARCHITECTURE.md`) : fonctionnalités, fichiers et fonctions,
  flux des données, cache et données de session.
- La **table d'harmonisation 2025 / 2026** (`docs/HARMONISATION.md`), si l'on compare les deux années.
- Les **notebooks d'exploration** partagés avec le groupe.
- Un historique Git lisible : socle commun sur `main`, puis une branche par axe.
- La **soutenance** de 20 minutes (5 min de démo, 15 min de questions).
- Bonus : l'app déployée en ligne.

## Structure prévue

Proposition de départ, à ajuster quand l'architecture sera arrêtée :

```text
.
├── app.py                  # Tableau de bord principal (page d'accueil Streamlit)
├── pages/                  # Une page Streamlit par axe d'analyse
│   ├── 1_axe_1.py
│   ├── ...
│   └── 6_axe_6.py
├── so_app/                 # Logique d'analyse, sans Streamlit
│   ├── data.py             #   chargement et nettoyage des données
│   ├── population.py       #   filtres de population et description (qui, année, n)
│   └── ...                 #   indicateurs partagés
├── get_data.py             # Téléchargement des enquêtes 2026 (et 2025) dans data/
├── data/                   # Données téléchargées, jamais commitées
├── notebooks/              # Notebooks d'exploration
├── docs/
│   ├── Final_Project_Stack_Overflow.pdf  # Sujet original (anglais)
│   ├── sujet.md            # Synthèse du sujet en français
│   ├── utilisation-agents-ia-github.md  # Guide Git, GitHub et agents IA pour débutants
│   ├── ARCHITECTURE.md     # Architecture technique (à rédiger)
│   └── HARMONISATION.md    # Correspondances 2025 / 2026 (à rédiger)
├── Decisions/              # Décisions du projet : quoi, comment, pourquoi
├── AGENTS.md               # Règles pour les agents IA (CLAUDE.md y renvoie)
├── pyproject.toml
└── README.md
```

Principe clé du sujet : **l'analyse est séparée de l'interface**. Les pages Streamlit appellent des fonctions de
`so_app/` et ne font pas de calcul elles-mêmes.

## Installation

*À compléter quand le socle sera en place.* Version visée, sur le modèle de l'app Olist du cours (dépendances gérées
avec [uv](https://docs.astral.sh/uv/)) :

```bash
git clone https://github.com/Alban121/Data-Visualisation-Project.git
cd Data-Visualisation-Project
uv sync                          # crée .venv et installe les dépendances
uv run python get_data.py        # télécharge les données dans data/ (une seule fois)
uv run streamlit run app.py      # lance l'app sur http://localhost:8501
```

## Données

- [Stack Overflow Developer Survey 2026](https://survey.stackoverflow.co/2026) : `survey_results_public.csv` et
  `survey_results_schema.csv`, archive officielle `StackExchange/Survey` sur GitHub (dossier `packages/archive/2026`).
- Enquête 2025 (optionnelle) : même archive, dossier `packages/archive/2025`.

Les fichiers sont stockés avec Git LFS : `get_data.py` doit passer par `media.githubusercontent.com`, pas par le lien
« raw ». Les données ne sont jamais commitées dans ce dépôt.
