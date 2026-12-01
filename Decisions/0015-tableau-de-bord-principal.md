# 0015. Tableau de bord principal : contenu, formulation du message et liste des agents américains

- **Date** : 2026-12-01
- **Statut** : Proposée
- **Auteur** : LindaMinet

## Contexte
Le sujet demande un tableau de bord principal qui porte un message pour le commanditaire, puis donne accès aux axes.
`app.py` n'était qu'une version provisoire du socle (titre en forme de question, quatre chiffres, aucune figure).
En recalculant le message de la décision [0003](0003-theme-commanditaire-message.md), une partie ne tient pas pour le
cloud : 97 % des utilisateurs français de Mistral AI utilisent aussi un modèle américain, mais seulement 58 % pour
OVHcloud et 62 % pour Scaleway. « Presque toujours en complément » est vrai pour l'IA, pas pour le cloud.

## Décision
- **Titre = le message**, calculé à partir des données : « En France, 2,5 fois plus de Mistral et 6 fois plus
  d'OVHcloud qu'en Europe de l'Ouest, le plus souvent en complément des solutions américaines ».
  « Le plus souvent » remplace « presque toujours » : c'est vrai pour les quatre solutions suivies (plus de la moitié
  de leurs utilisateurs). Si une solution passait sous la moitié, le titre le dirait automatiquement.
- **Quatre solutions françaises** : Mistral AI (modèles d'IA), Mistral Vibe (agents de code), OVHcloud et Scaleway
  (cloud), avec un chiffre clé chacune.
- **Deux figures** : (1) part d'utilisateurs en France et en Europe de l'Ouest, avec intervalles de confiance et
  rapport ; (2) part des utilisateurs français qui utilisent aussi une solution américaine de la même famille.
- **Les six axes** : un bloc par axe avec son constat et un lien vers sa page.
- **Solutions américaines** : modèles d'IA = liste de l'axe 1 (`llm.US_VENDORS`) ; cloud = liste de l'axe 3
  (`cloud.US_HYPERSCALERS`) ; agents de code = Amazon Q Developer, Claude Code, Cursor, Devin, Gemini Code Assist,
  GitHub Copilot, Google Antigravity, Google Jules, OpenAI Codex, Replit Agent, Windsurf (`dashboard.US_CODING_AGENTS`).
- **Pas de comparaison avec 2025** sur le tableau de bord tant qu'elle n'est pas harmonisée dans
  `docs/HARMONISATION.md`, même si la décision 0003 cite un chiffre 2025 pour Mistral.

## Fonctionnement
Calculs dans `so_app/dashboard.py` (`france_vs_europe`, `alongside_us`, `message`, `summary_lines`), figures dans
`so_app/dashboard_charts.py`, page `app.py`, tests `tests/test_dashboard.py`. Rien n'est filtré sur l'accueil : les
filtres sont dans les axes.

## Raisons
- **Le jury voit l'accueil en premier** (démo : « le tableau de bord et son message ») : il doit affirmer le message et
  montrer les deux chiffres qui le portent, avec leur population.
- **Titre calculé** : il ne peut pas contredire les figures en dessous.
- **Mêmes listes que les axes** : un chiffre du tableau de bord se retrouve à l'identique dans l'axe correspondant.
- **Honnêteté sur le cloud** : un jury qui ouvre l'axe 3 verrait que 58 % n'est pas « presque toujours ».
- Option écartée : garder « presque toujours » et ne montrer que Mistral (le message cite aussi OVHcloud).

## Conséquences
- Si le groupe accepte cette décision, la décision 0003 passe au statut « Remplacée par 0015 » pour la formulation du
  message (le sujet, le commanditaire et la question ne changent pas).
- Un axe qui change son constat met à jour sa ligne dans `dashboard.AXES`.
