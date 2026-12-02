# Architecture technique

> Premier document que lit le jury. Il dit où se trouve chaque fonctionnalité, comment les données vont du fichier
> brut à chaque figure, et ce qui est gardé en cache ou en session. Tout changement d'architecture met ce document
> à jour (règle de `AGENTS.md`).

## Vue d'ensemble

```text
get_data.py ──► data/2026/*.csv, data/2025/*.csv        (téléchargés, jamais commités)
                     │
                     ▼
so_app/data.py        load_survey(year)                  lecture brute, conversions numériques
                     │
                     ▼
so_app/population.py  keep_zones, add_experience_band    France / Europe de l'Ouest (décision 0004), tranches
                     │
                     ▼
ui/common.py          get_zoned_survey(year)             @st.cache_data : lu une fois par serveur
                     │
        ┌────────────┴─────────────┐
        ▼                          ▼
app.py (tableau de bord)     pages/N_Axe.py (un axe par page)
        │                          │  filtres (widgets) ─► fonctions so_app/<axe>.py ─► tableaux pandas
        │                          │                                                 └► figures so_app/<axe>_charts.py
        └──────── so_app/multiselect.py : parts sur les questions à choix multiples (dénominateur explicite)
```

**Règle de partage : ce qui sert à plusieurs axes vit dans le socle** (décision 0014). Un axe importe
`so_app/stats.py`, `so_app/style.py` et `so_app/population.py`, jamais le module d'un autre axe. Chaque axe garde
ses propres groupes de métiers, justifiés dans sa décision.

**Langue : toute l'app est en anglais** (décision 0019). Les libellés partagés (zones, tranches d'expérience, tailles
d'organisation, format `12.3%`, légende de population, avertissement « volontaires ») sont écrits une seule fois en
anglais dans `so_app/population.py` et `so_app/style.py`. Les documents du dépôt restent en français.

**Menu : `st.navigation`** (décision 0020). `app.py` est le point d'entrée : il déclare l'accueil (fonction
`home()`, page par défaut) puis une page par axe, à partir de `so_app/dashboard.AXES` (fichier et titre). Le menu
affiche donc « Home » et « Axis N · titre » en anglais, sans renommer les fichiers de `pages/`.

**Règle centrale : l'analyse est séparée de l'interface.**

- `so_app/` ne contient **aucun import de Streamlit**. Chaque fonction prend un `DataFrame` et rend un `DataFrame`,
  un nombre ou une figure matplotlib. Elle est utilisable telle quelle dans un notebook ou un test.
- `ui/`, `app.py` et `pages/` sont les seuls fichiers qui importent Streamlit. Ils lisent les filtres, appellent
  `so_app/` et affichent le résultat. Ils ne font pas de calcul.

## Fonctionnalités et fichiers

| Fonctionnalité | Fichiers | Fonctions principales |
|---|---|---|
| Téléchargement des données | `get_data.py` | `download`, `fetch`, `main` |
| Chargement | `so_app/data.py` | `load_survey`, `load_schema` |
| Populations (zones, tranches d'expérience, tailles d'organisation, filtres, seuil) | `so_app/population.py` | `add_zone`, `keep_zones`, `add_experience_band`, `ORG_SIZE_GROUPS`, `filter_by_selections`, `is_reliable`, `Population.caption` |
| Statistiques partagées | `so_app/stats.py` | `wilson_interval` (intervalle de confiance à 95 %), `intervals_overlap` |
| Apparence commune des figures | `so_app/style.py` | couleurs `HIGHLIGHT`, `CONTEXT`, `CONTEXT_DARK`, `TEXT` ; formats `pct`, `ratio` |
| Questions à choix multiples | `so_app/multiselect.py` | `split_options`, `has_option`, `count_options`, `share_selecting` |
| Cache et éléments communs des pages | `ui/common.py` | `ensure_survey_files`, `get_survey`, `get_zoned_survey`, `volunteer_note`, `population_caption` |
| Tableau de bord principal (message, 2 figures, liens vers les axes) | `app.py`, `so_app/dashboard.py`, `so_app/dashboard_charts.py` | `france_vs_europe`, `alongside_us`, `message`, `summary_lines`, `AXES` ; `fig_france_vs_europe`, `fig_alongside_us` |
| Tests du socle et du tableau de bord | `tests/test_socle.py`, `tests/test_dashboard.py` | |
| Axe 4 · Usages, co-usages et comparaison 2025 / 2026 | `so_app/microsoft.py`, `so_app/microsoft_charts.py` | `filter_experience`, `usage_shares`, `co_usage_shares`, `share_bars` |

Chaque axe ajoute une ligne à ce tableau (voir « Axes » plus bas).

## Flux des données

1. **Téléchargement** (`get_data.py`) : les fichiers de l'archive officielle sont copiés dans `data/<année>/` depuis
   `media.githubusercontent.com` (Git LFS). Un fichier déjà présent n'est pas retéléchargé ; un téléchargement
   interrompu ne laisse pas de fichier partiel (fichier `.part` renommé à la fin).
   Si un fichier manque quand l'app le lit, `ui.common.get_survey` appelle d'abord `ensure_survey_files(année)`
   (`@st.cache_resource`), qui télécharge avec `get_data.fetch` les seuls fichiers lus par `so_app.data` (réponses
   et schéma, sans le PDF 2025). Un échec devient une `FileNotFoundError`, affichée par `missing_data_stop`
   (décision 0021).
2. **Lecture** (`load_survey`) : une ligne par répondant, colonnes telles que publiées. `WorkExp` et `YearsCode`
   sont convertis en nombres (une réponse non numérique devient manquante).
3. **Population** (`keep_zones`) : seuls les répondants de France et d'Europe de l'Ouest sont gardés, avec une
   colonne `Zone`. Tous les statuts d'emploi sont gardés (décision 0004).
4. **Calcul** : chaque part d'une question à choix multiples est calculée par `share_selecting`. **Le dénominateur
   est le nombre de répondants de la zone qui ont répondu à cette question** (`n_answered`), jamais tous les
   répondants. Il change donc d'une question à l'autre et il est affiché.
5. **Affichage** : chaque figure porte en dessous sa population (`Population.caption`) : qui, quelle année, combien
   de répondants. Sous le seuil `MIN_N`, le chiffre est signalé comme fragile.

## Cache et données de session

| Quoi | Où | Pourquoi |
|---|---|---|
| Présence des fichiers d'une année | `ui.common.ensure_survey_files` (`@st.cache_resource`) | Le téléchargement des fichiers manquants n'est tenté qu'une fois par année et par serveur ; un échec n'est pas mis en cache. |
| Réponses brutes d'une année | `ui.common.get_survey` (`@st.cache_data`) | Les réponses sont lues une fois par année et sélection de colonnes, puis partagées entre pages et utilisateurs. |
| Réponses France + Europe de l'Ouest avec zone et tranche | `ui.common.get_zoned_survey` (`@st.cache_data`) | Évite de refaire le filtrage à chaque interaction. L'accueil et l'axe 4 demandent les seules colonnes qu'ils utilisent. |
| Valeurs des filtres de chaque page | `st.session_state`, dans un dictionnaire par axe (ex. `axe2_filters`, `axe6_filters`) | Streamlit oublie l'état d'un widget quand sa page n'est plus affichée : chaque page recopie les valeurs choisies dans ce dictionnaire et s'en sert comme valeurs par défaut, pour les retrouver en revenant. Les clés sont préfixées par l'axe (`axe2_…`) pour ne pas se mélanger. |
| Bouton « Réinitialiser les filtres » | `st.session_state`, un compteur par axe (ex. `axe2_filters_version`) | Technique de l'app Olist du cours : le compteur fait partie de la clé de chaque widget ; l'incrémenter fait redessiner les filtres avec leurs valeurs par défaut. |

Les résultats de calcul ne sont pas mis en cache : sur ~4 000 répondants, ils prennent quelques millisecondes.

## Axes

| Axe | Page | Analyse | Figures | Tests |
|---|---|---|---|---|
| 1. IA générative : Mistral face aux modèles américains | `pages/1_IA_generative.py` | `so_app/llm.py` : `filter_respondents`, `usage_and_intent`, `loyalty`, `alongside_us_vendors`, `wilson_interval`, `key_figures` | `so_app/llm_charts.py` : `fig_france_vs_europe`, `fig_used_vs_wanted`, `fig_loyalty`, `fig_alongside_us` | `tests/test_llm.py` |
| 2. Agents de code (LindaMinet) | `pages/2_Agents_de_code.py` | `so_app/agents.py` : `usage_and_intent`, `france_vs_europe`, `retention`, `agents_per_user`, `companions`, `share_by_segment`, `key_figures` | `so_app/agents_charts.py` : `fig_france_vs_europe`, `fig_used_vs_wanted`, `fig_retention`, `fig_agents_per_user`, `fig_share_by_segment` | `tests/test_agents.py` |
| 3. Cloud : OVHcloud et Scaleway face aux grands fournisseurs américains (jerrywng) | `pages/3_Cloud_FR_vs_US.py` | `so_app/cloud.py` : `add_profile_columns`, `filter_respondents`, `platform_shares`, `french_adoption`, `french_cloud_cooccurrence`, `ecosystem_distribution`, `have_vs_want`, `paired_intentions`, `profiles_by_zone`, `question_populations` | `so_app/cloud_charts.py` : `adoption_hover_chart`, `fig_adoption_compact`, `fig_ecosystem`, `fig_cooccurrence`, `fig_interest_dumbbell`, `fig_paired_interest`, `fig_profiles_heatmap` | `tests/test_cloud.py` |
| 4. Écosystème Microsoft et logiciels libres | `pages/4_Microsoft_et_logiciels_libres.py` | `so_app/microsoft.py` | `so_app/microsoft_charts.py` | `tests/test_microsoft.py` |
| 5. Réticences envers l'IA (paulfvt) | `pages/5_Reticences_IA.py` | `so_app/reticences.py` | `so_app/reticences_charts.py` | `tests/test_reticences.py` |
| 6. Qui choisit les solutions françaises ? (Alban121) | `pages/6_Qui_choisit_les_solutions_francaises.py` | `so_app/choix.py` (`filter_respondents` et `wilson_interval` viennent du socle, décision 0014) | `so_app/choix_charts.py` | `tests/test_choix.py` |

Détail de l'axe 1 : décisions [0011](../Decisions/0011-axe1-definitions.md) (indicateurs) et [0019](../Decisions/0019-app-entierement-en-anglais.md) (app en anglais, qui remplace la 0018), exploration `notebooks/axe1_ia_generative.ipynb`.

Détail de l'axe 2 : décision [0009](../Decisions/0009-axe2-definitions.md), brief
[`docs/axes/axe2-agents-de-code.md`](axes/axe2-agents-de-code.md), exploration `notebooks/axe2_agents_de_code.ipynb`.
Filtres de l'axe 2 dans `st.session_state` : `axe2_filters` (valeurs choisies, retrouvées en revenant sur la page),
`axe2_filters_version` (compteur du bouton de remise à zéro), les widgets `axe2_<filtre>_<version>`, et
`axe2_segment` (groupe de comparaison de l'onglet « Les utilisateurs »).

Détail de l'axe 3 : décision [0016](../Decisions/0016-axe3-cloud-definitions.md). La page met en cache, en plus du
socle, la lecture de l'enquête avec ses colonnes de profil (`load_profiles`, `@st.cache_data`). Filtres de l'axe 3
dans `st.session_state` : `axe3_filters` (expérience, taille d'organisation, rôle), `axe3_filters_version` (compteur
du bouton de remise à zéro) et les widgets `axe3_v4_<filtre>_<version>`. Les contrôles propres à chaque onglet
(plateformes affichées, zone, vue) ne changent que leur graphique.

L'axe 4 charge uniquement les colonnes d'usage, de pays et d'expérience via `get_zoned_survey`. Cette lecture limite
la mémoire nécessaire pour comparer les deux éditions. La page applique le filtre d'expérience et fait calculer les
effectifs et les parts par `microsoft.py` à partir de la colonne d'usage harmonisée, puis les transmet à
`share_bars`. L'onglet historique affiche une commande de téléchargement si 2025 manque. Les autres vues utilisent
2026. Les filtres et choix de chaque famille sont conservés dans `axe4_filters` (famille, expérience, paire, zone
historique). Le compteur `axe4_filters_version` réinitialise leurs widgets. Les calculs et figures sont produits à
chaque interaction à partir des réponses déjà mises en cache par le socle.

Détail de l'axe 6 : décision [0012](../Decisions/0012-axe6-definitions.md), exploration
`notebooks/axe6_qui_choisit_solutions_francaises.ipynb` (mêmes fonctions que la page : `so_app/choix.py` et
`so_app/choix_charts.py`).

## Reproductibilité

- Dépendances figées dans `uv.lock` (Python 3.13).
- Depuis un clone neuf : `uv sync`, `uv run python get_data.py`, `uv run streamlit run app.py` (voir le README).
  Sans `get_data.py`, l'app télécharge elle-même les enquêtes manquantes au premier lancement (décision 0021).
- Tests : `uv run pytest`.
