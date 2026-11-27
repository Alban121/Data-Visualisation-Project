# 0006. Les remarques du groupe sont centralisées dans `remarques.md`

- **Date** : 2026-11-27
- **Statut** : Acceptée
- **Auteur** : paulfvt

## Contexte
Le sujet DINUM a été retenu ([0003](0003-theme-commanditaire-message.md)) avec des points encore discutables. Les
critiques et doutes des membres risquent de se perdre dans des conversations ou des branches, alors que chacun doit
pouvoir expliquer toute l'app et que le jury lit l'historique du dépôt.

## Décision
Toutes les remarques du groupe sur le projet sont écrites dans un seul fichier, [`remarques.md`](../remarques.md), à
la racine du dépôt. La règle est ajoutée dans `AGENTS.md`, section « Remarques ».

## Fonctionnement
Chaque remarque est une section numérotée (R1, R2…) avec sa date, son auteur, ce qu'elle concerne, son statut
(Ouverte, Traitée par NNNN, Écartée) et les faits qui la justifient. Quand une remarque est réglée, la décision est
écrite dans `Decisions/` et la remarque renvoie vers elle. Une remarque n'est jamais effacée.

## Raisons
- Un seul endroit où trouver les points ouverts, pour le groupe comme pour les agents IA.
- Séparer les remarques (questions ouvertes) des décisions (choix arrêtés) garde le dossier `Decisions/` lisible.
- Option écartée : les issues GitHub. Elles sortent du dépôt cloné et ne sont pas lues par les agents IA au démarrage.

## Conséquences
- Les agents IA consultent les remarques ouvertes avant de proposer un changement.
- Les premières remarques (R1 à R5) portent sur le sujet retenu et sont à traiter par de nouvelles décisions.
