# Décisions du projet

Ce dossier garde la trace des **décisions d'architecture** et des **autres décisions importantes** du projet :
ce qui a été décidé, comment ça fonctionne, et pourquoi on l'a choisi. Il sert au groupe, qui doit pouvoir expliquer
toute l'app, et au jury, qui lit l'historique et demande les raisons des choix.

## Règle

Dès qu'une décision importante est prise, elle est ajoutée ici, dans la même pull request que le changement qu'elle
justifie (ou juste après si la décision précède le code).

Exemples de décisions à consigner : choix du thème et du commanditaire, découpage en axes, structure des fichiers,
bibliothèque de graphiques, stratégie de cache, définition d'une population, harmonisation d'une question entre 2025
et 2026, traitement des valeurs manquantes, conventions Git.

## Format

Un fichier par décision, nommé `NNNN-titre-court.md` (numéro sur 4 chiffres, sans accents ni espaces), à partir du
modèle ci-dessous. Une décision n'est jamais effacée : si elle change, on en écrit une nouvelle qui la remplace et on
passe l'ancienne au statut « Remplacée par NNNN ».

```markdown
# NNNN. Titre de la décision

- **Date** : AAAA-MM-JJ
- **Statut** : Proposée | Acceptée | Remplacée par NNNN
- **Auteur** : pseudo GitHub

## Contexte
Le problème à résoudre et les contraintes (sujet, données, équipe).

## Décision
Ce qui a été décidé, en une ou deux phrases.

## Fonctionnement
Comment ça marche concrètement : fichiers et fonctions concernés, flux des données, exemple.

## Raisons
Pourquoi ce choix, et les options écartées avec la raison de leur rejet.

## Conséquences
Ce que ça implique pour la suite (contraintes, travail à faire, risques).
```

## Index

| N° | Décision | Statut |
|---|---|---|
| [0001](0001-regles-agents-dans-agents-md.md) | Les règles des agents IA sont dans `AGENTS.md` | Acceptée |
| [0002](0002-nommage-des-branches.md) | Convention de nommage des branches | Acceptée |
| [0003](0003-theme-commanditaire-message.md) | Thème, commanditaire et message du tableau de bord | Acceptée |
| [0004](0004-populations-comparees.md) | Populations comparées : France et Europe de l'Ouest | Acceptée |
| [0005](0005-six-axes-analyse.md) | Les six axes d'analyse | Acceptée |
| [0006](0006-fichier-remarques.md) | Les remarques du groupe sont centralisées dans `remarques.md` | Acceptée |
| [0007](0007-socle-technique.md) | Socle technique : outils, structure des fichiers et cache | Acceptée |
| [0008](0008-seuil-effectif-minimal.md) | Seuil d'effectif minimal : 30 répondants | Acceptée |
| [0009](0009-axe2-definitions.md) | Axe 2 (agents de code) : indicateurs, filtres et absence de comparaison 2025 | Acceptée |
| [0010](0010-axe5-definitions.md) | Axe 5 (réticences envers l'IA) : indicateurs, groupes de profils, pas de 2025 | Acceptée |
| [0011](0011-axe1-definitions.md) | Axe 1 (IA générative) : indicateurs, filtres et comparaison 2025 reportée | Acceptée |
| [0012](0012-axe6-definitions.md) | Axe 6 (qui choisit les solutions françaises ?) : indicateur, rôles d'achat, groupes, pas de 2025 | Acceptée |
| [0013](0013-axe4-microsoft-logiciels-libres.md) | Usages de l'écosystème Microsoft et des logiciels libres | Acceptée |
| [0014](0014-logique-partagee-socle.md) | La logique utilisée par plusieurs axes vit dans le socle | Proposée |
| [0015](0015-tableau-de-bord-principal.md) | Tableau de bord principal : contenu, formulation du message et liste des agents américains | Proposée |
| [0016](0016-axe3-cloud-definitions.md) | Axe 3 (cloud : OVHcloud et Scaleway) : indicateurs, groupes de profils, filtres, pas de 2025 | Proposée |
| [0017](0017-question-commanditaire-et-role-des-axes.md) | Question du commanditaire précisée (solutions françaises, intérêt de la DINUM) et rôle des axes 4 et 5 | Acceptée |
| [0018](0018-axe1-affichage-anglais.md) | Axe 1 : la page s'affiche en anglais | Remplacée par [0019](0019-app-entierement-en-anglais.md) |
| [0019](0019-app-entierement-en-anglais.md) | Toute l'app est en anglais | Acceptée |
| [0020](0020-menu-st-navigation.md) | Le menu de l'app est construit avec `st.navigation` (titres en anglais, aucun fichier renommé) | Acceptée |
| [0021](0021-telechargement-auto-des-donnees.md) | L'app télécharge elle-même les enquêtes manquantes au premier lancement (mise en ligne) | Proposée |
