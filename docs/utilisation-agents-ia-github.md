# Utilisation des agents IA dans GitHub

Guide pour les membres du groupe qui débutent avec Git, GitHub ou les agents IA (Claude Code, Copilot, Codex, Cursor…).
Il résume les règles et les conventions du projet. Les règles complètes pour les agents sont dans
[`AGENTS.md`](../AGENTS.md), et les décisions du projet dans [`Decisions/`](../Decisions/README.md).

> **À retenir :** l'historique du dépôt est lu pour la notation. Il doit montrer clairement qui a fait quoi. Chacun
> travaille sur sa propre branche, avec son propre compte, et passe par une pull request pour arriver sur `main`.

## 1. Le vocabulaire en 2 minutes

| Mot | Ce que c'est |
|---|---|
| **Dépôt** (*repository*) | Le dossier du projet, avec tout son historique, hébergé sur GitHub. |
| **Cloner** | Télécharger le dépôt sur ton ordinateur (une seule fois). |
| **Commit** | Une sauvegarde d'un changement, avec un message qui dit ce qui a changé. Il porte ton nom. |
| **Branche** | Une copie de travail parallèle. On travaille sur sa branche sans casser `main`. |
| **`main`** | La branche principale, qui contient la version validée du projet. On n'y travaille jamais directement. |
| **Push** | Envoyer tes commits de ton ordinateur vers GitHub. |
| **Pull** | Récupérer sur ton ordinateur les changements des autres. |
| **Pull request (PR)** | Une demande pour fusionner ta branche dans `main`. Les autres peuvent la relire avant. |
| **Merge** | La fusion d'une branche dans `main`, une fois la PR acceptée. |
| **Conflit** | Deux personnes ont modifié les mêmes lignes : Git demande de choisir la bonne version. |

## 2. Se préparer (une seule fois)

1. Crée un compte sur [github.com](https://github.com) si tu n'en as pas, et accepte l'invitation au dépôt
   (dans tes mails, ou sur github.com dans les notifications).
2. Installe [Git](https://git-scm.com/downloads) et [uv](https://docs.astral.sh/uv/) (le gestionnaire Python du cours).
3. Dis à Git qui tu es, avec **le même e-mail que ton compte GitHub**, sinon tes commits ne te seront pas attribués :

   ```bash
   git config --global user.name "Prénom Nom"
   git config --global user.email "ton-email-github@exemple.fr"
   ```

4. Clone le dépôt dans le dossier de ton choix :

   ```bash
   git clone https://github.com/Alban121/Data-Visualisation-Project.git
   cd Data-Visualisation-Project
   ```

   Le dépôt est privé : à la première connexion, Git ouvre une fenêtre pour te connecter à GitHub.

## 3. Le cycle de travail, étape par étape

À chaque nouvelle tâche (un graphique, un filtre, une page, de la documentation) :

```bash
# 1. Repartir de la dernière version de main
git checkout main
git pull

# 2. Créer ta branche (voir la convention de nommage plus bas)
git checkout -b axe-salaires/filtre-experience-TonPseudo

# 3. Travailler, puis enregistrer chaque changement dans un commit
git status                       # voir ce qui a changé
git add chemin/du/fichier.py     # choisir les fichiers à enregistrer
git commit -m "Ajoute le filtre par années d'expérience"

# 4. Envoyer ta branche sur GitHub
git push -u origin axe-salaires/filtre-experience-TonPseudo
```

5. Sur la page du dépôt GitHub, un bouton **Compare & pull request** apparaît : ouvre la PR, explique en quelques
   lignes ce que tu as fait, et préviens le groupe.
6. Une fois la PR relue et acceptée, elle est fusionnée (**Merge**) dans `main`. Ne fusionne pas la PR de quelqu'un
   d'autre sans son accord.

## 4. Les conventions du projet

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

## 5. Travailler avec un agent IA

### Ce que l'agent sait déjà

Les agents lisent automatiquement les règles du projet : Claude Code lit `CLAUDE.md`, qui importe `AGENTS.md`, et la
plupart des autres outils lisent `AGENTS.md`. Tu n'as pas besoin de lui répéter les conventions, mais tu peux lui
demander de les relire en cas de doute.

### Bien lui demander

- Lance l'agent **dans le dossier du dépôt**, sur **ta branche**.
- Donne-lui une tâche précise : « Sur ma branche, ajoute un filtre par pays à la page de l'axe salaires ».
- Dis-lui de poser des questions s'il lui manque une information plutôt que d'inventer.
- Demande-lui d'expliquer ce qu'il a fait : au moment de la soutenance, **c'est toi** qui dois savoir expliquer le code.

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

## 6. En cas de problème

| Situation | Que faire |
|---|---|
| `git push` est refusé | Quelqu'un a poussé avant toi sur la même branche : `git pull`, puis `git push`. |
| Conflit pendant un `git pull` ou un merge | Ouvre les fichiers signalés, garde la bonne version entre `<<<<<<<` et `>>>>>>>`, puis `git add` et `git commit`. Demande de l'aide si tu hésites. |
| Tu as travaillé sur `main` par erreur, sans commiter | `git checkout -b nom-de-ta-branche` : tes changements te suivent sur la nouvelle branche. |
| Tu ne sais plus où tu en es | `git status` te dit sur quelle branche tu es et ce qui a changé. |
| Tu as un doute | Demande au groupe avant de forcer quoi que ce soit. Git permet presque toujours de revenir en arrière. |
