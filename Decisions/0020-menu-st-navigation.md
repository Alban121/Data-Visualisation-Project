# 0020. Le menu de l'app est construit avec `st.navigation`

- **Date** : 2026-12-02
- **Statut** : Acceptée
- **Auteur** : Alban121

## Contexte
Avec la découverte automatique du dossier `pages/`, Streamlit écrit le menu à partir des noms de fichiers :
« IA generative », « Agents de code », « Reticences IA »… Ces libellés restaient en français, et sans accents,
alors que toute l'app est en anglais (décision [0019](0019-app-entierement-en-anglais.md)). Renommer les fichiers
aurait changé les liens, l'historique de chaque axe et la documentation, la veille du rendu.

## Décision
`app.py` construit le menu avec `st.navigation` : une page d'accueil (« Home ») puis une entrée par axe, titrée
« Axis N · titre de l'axe ». Aucun fichier n'est renommé ni déplacé.

## Fonctionnement
- `app.py` définit la fonction `home()`, qui contient le tableau de bord, et la déclare comme page par défaut
  (`st.Page(home, title="Home", default=True)`).
- Les six pages viennent de `so_app/dashboard.AXES` : chemin du fichier (`pages/N_….py`) et titre de l'axe. Le menu
  et les cartes de l'accueil (`st.page_link`) lisent donc la même liste, dans le même ordre.
- `st.navigation(menu).run()` affiche la page choisie. Le dossier `pages/` n'est plus parcouru automatiquement.
- La commande de lancement ne change pas : `uv run streamlit run app.py`.

## Raisons
- Les titres du menu sont en anglais et identiques à ceux des cartes de l'accueil.
- Aucun renommage : pas de lien cassé, l'historique Git de chaque page reste lisible.
- Option écartée : renommer les fichiers en anglais. Plus de changements pour le même résultat dans le menu, et
  `AGENTS.md` demande un accord explicite pour tout renommage.

## Conséquences
- Une nouvelle page doit être ajoutée à `so_app/dashboard.AXES` pour apparaître dans le menu.
- Les adresses des pages restent dérivées des noms de fichiers (par exemple `/Agents_de_code`).
