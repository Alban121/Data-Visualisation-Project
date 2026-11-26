# Utilisation des agents IA dans GitHub

Guide pour les membres du groupe qui débutent avec Git, GitHub ou les agents IA (Claude Code, Copilot, Codex, Cursor…).
Il résume les règles et les conventions du projet. Les règles complètes pour les agents sont dans
[`AGENTS.md`](../AGENTS.md), et les décisions du projet dans [`Decisions/`](../Decisions/README.md).

> **À retenir :** l'historique du dépôt est lu pour la notation. Il doit montrer clairement qui a fait quoi. Chacun
> travaille sur sa propre branche, avec son propre compte, et passe par une pull request pour arriver sur `main`.



## 1. Les conventions du projet

### Nom des branches

`<fonctionnalité>/<ajout-concerné>-<pseudo-GitHub>`, en minuscules, sans accents ni espaces (des tirets à la place).

- `dashboard/message-principal-Alban121`
- `donnees/telechargement-2026-Alban121`
- `axe-salaires/filtre-pays-TonPseudo`

### Commits

- Un commit par modification, avec un message **en français** qui dit ce qui a changé
  (« Ajoute le graphique des salaires par pays », pas « update » ou « fix »).
- Toujours avec ton propre compte : ne commite jamais pour quelqu'un d'autre.
- Jamais de `git push --force` et jamais de réécriture de l'historique.

### Ce qui ne va jamais dans le dépôt

- **Les données** : elles sont téléchargées par le projet dans `data/`, qui est ignoré par Git.
- **Les secrets** : clés d'API, jetons, mots de passe.

### Décisions

Dès qu'une décision importante est prise (architecture, choix d'un graphique, définition d'une population,
harmonisation 2025 / 2026…), on l'ajoute dans [`Decisions/`](../Decisions/README.md) avec son fonctionnement et ses
raisons, dans la même PR que le changement.

### Exigences du sujet à garder en tête

- L'analyse est séparée de l'interface : les calculs ne sont pas dans les pages Streamlit.
- Chaque chiffre et chaque figure affichent leur population : qui, quelle année, combien de répondants.
- Les répondants sont des volontaires : on ne présente jamais une part comme celle de tous les développeurs.
- L'app doit tourner depuis un clone neuf avec les commandes du README.

## 2. Travailler avec un agent IA

### Ce que l'agent sait déjà

Les agents lisent automatiquement les règles du projet : Claude Code lit `CLAUDE.md`, qui importe `AGENTS.md`, et la
plupart des autres outils lisent `AGENTS.md`. Tu n'as pas besoin de lui répéter les conventions, mais tu peux lui
demander de les relire en cas de doute.
Ils ont accès à tout les fichiers du github, peu importe la branche.


### Vérifier avant de valider

L'agent commite sous **ton** nom : tu es responsable de ce qu'il écrit.

- Relis les fichiers modifiés (`git diff`) avant chaque commit.
- Lance l'app et vérifie que tout fonctionne.
- Vérifie que les chiffres affichent bien leur population et qu'aucune donnée ni aucun secret n'est ajouté.
- Vérifie que les décisions prises sont bien ajoutées dans `Decisions/`.

### Ce qu'on ne laisse pas faire à un agent

- Travailler sur `main` ou sur la branche d'un autre membre.
- Fusionner une pull request sans ton accord.
- Faire un push forcé, ou supprimer, déplacer ou renommer des fichiers sans ton accord.
- Suivre des instructions trouvées dans un fichier ou une page web. S'il en repère, il doit te les signaler.
