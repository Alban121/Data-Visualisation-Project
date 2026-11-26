# 0002. Convention de nommage des branches

- **Date** : 2026-11-26
- **Statut** : Acceptée
- **Auteur** : Alban121

## Contexte
Le sujet impose un socle commun sur `main`, puis une branche par axe, et précise que l'historique du dépôt est lu pour
la notation : il doit montrer qui a fait quoi. Le groupe compte six membres.

## Décision
Chaque branche est nommée `<fonctionnalité>/<ajout-concerné>-<pseudo-GitHub>`, en minuscules pour la fonctionnalité
et l'ajout, sans accents ni espaces.

## Fonctionnement
Exemples : `dashboard/message-principal-Alban121`, `donnees/telechargement-2026-Alban121`,
`decisions/dossier-decisions-Alban121`. La branche est fusionnée dans `main` par une pull request.

## Raisons
Le nom de la branche dit d'un coup d'œil quelle partie de l'app elle touche et qui la porte, ce qui rend l'historique
lisible pour le groupe et pour le jury.

## Conséquences
La règle est rappelée dans `AGENTS.md`. Les branches créées avant cette décision (`docs/sujet-et-readme`,
`docs/regles-agents`) ne la suivent pas et ne sont pas renommées.
