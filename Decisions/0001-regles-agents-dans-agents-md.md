# 0001. Les règles des agents IA sont dans `AGENTS.md`

- **Date** : 2026-11-26
- **Statut** : Acceptée
- **Auteur** : Alban121

## Contexte
Les membres du groupe utilisent des agents IA différents (Claude Code, Copilot, Codex…). Chacun lit son propre fichier
de consignes : `CLAUDE.md` pour Claude, `AGENTS.md` pour la plupart des autres.

## Décision
Les règles sont écrites une seule fois, dans `AGENTS.md`. `CLAUDE.md` ne fait que renvoyer vers `AGENTS.md` et
l'importer avec la ligne `@AGENTS.md`.

## Fonctionnement
Claude Code charge `CLAUDE.md` au démarrage ; l'import `@AGENTS.md` y ajoute le contenu d'`AGENTS.md`. Les autres
outils lisent `AGENTS.md` directement. Pour changer une règle, on ne modifie qu'`AGENTS.md`.

## Raisons
Deux copies des mêmes règles finissent par diverger. Un seul fichier garantit que tous les agents suivent les mêmes
consignes.

## Conséquences
Ne jamais écrire de règle directement dans `CLAUDE.md`.
