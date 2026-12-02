# 0021. L'app télécharge elle-même les enquêtes manquantes au premier lancement

- **Date** : 2026-12-02
- **Statut** : Proposée
- **Auteur** : Alban121

## Contexte

Le sujet donne un bonus pour l'app déployée en ligne. Sur Streamlit Community Cloud, le serveur clone le dépôt et
lance `app.py` : il n'exécute pas `get_data.py`. Or les données ne sont jamais commitées (`data/` est ignoré par Git),
donc l'app en ligne s'arrêterait sur « Data not found ».

## Décision

Quand un fichier d'enquête manque, l'app le télécharge elle-même avant de le lire, en réutilisant `get_data.py`.
`get_data.py` reste la commande conseillée en local et l'étape d'installation du README ne change pas.

## Fonctionnement

- `get_data.fetch(year, names=None, force=False)` télécharge les fichiers manquants d'une année (tous, ou seulement
  `names`). `main()` (ligne de commande) l'appelle pour chaque année ; le comportement en ligne de commande est le même.
- `ui/common.py` : `get_survey(year)` appelle d'abord `ensure_survey_files(year)`, décorée par `@st.cache_resource`
  (une fois par serveur et par année). Elle ne demande que les fichiers lus par `so_app/data.py`
  (`SURVEY_FILES` : réponses et schéma), pas le questionnaire PDF 2025.
- Toutes les pages passent par `get_survey`, donc aucune page n'est modifiée. Une page qui lit 2025 (axe 4) déclenche
  le téléchargement de 2025 à sa première ouverture.
- Un échec réseau devient une `FileNotFoundError` : les pages l'affichent déjà avec `missing_data_stop`. L'échec
  n'est pas mis en cache, le rechargement suivant réessaie.
- `so_app/` reste sans Streamlit : le téléchargement vit dans `get_data.py`, le déclenchement dans `ui/`.

## Raisons

- Aucune donnée dans le dépôt (exigence du sujet et de `AGENTS.md`), et un seul code de téléchargement (le même
  lien `media.githubusercontent.com`, le même contrôle du pointeur Git LFS).
- Options écartées : commiter les CSV (interdit, ~260 Mo) ; télécharger dans un script de démarrage propre à
  l'hébergeur (Community Cloud n'en propose pas) ; télécharger tout au lancement de `app.py` (le PDF 2025 est inutile
  à l'app et l'accueil n'a pas besoin de 2025).

## Conséquences

- Premier lancement d'un serveur neuf : environ une minute de plus (122 Mo pour 2026, 141 Mo pour 2025), avec un
  message d'attente. Ensuite, les fichiers restent sur le disque du serveur jusqu'à son redémarrage.
- Mesuré en local après l'ouverture des sept pages : environ 1,3 Go de mémoire pour le processus Streamlit. La limite
  de mémoire de Community Cloud n'a pas été vérifiée ; si l'app est arrêtée pour mémoire, il faudra lire moins de
  colonnes (comme le font déjà l'accueil et l'axe 4).
