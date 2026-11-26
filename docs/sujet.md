# Sujet du projet final : une app d'analyse Stack Overflow

> Synthèse en français du sujet distribué par l'enseignant (*Final Project: A Stack Overflow Analytics App*,
> cours Data Visualisation, ECE ING4, automne 2026). Le sujet original est dans
> [`Final_Project_Stack_Overflow.pdf`](Final_Project_Stack_Overflow.pdf) : en cas de doute, c'est lui qui fait foi.

## En une phrase

En groupe de cinq, construire de A à Z une **application Streamlit** qui exploite le
**Stack Overflow Developer Survey 2026** pour un **commanditaire du marché français**, avec la même méthode que l'app
Olist du cours, mais sans référence fournie à chaque étape.

## Ce que l'app doit faire

- S'ouvrir sur un **tableau de bord principal** qui porte **un message** pour le commanditaire.
- Proposer **cinq axes d'analyse approfondie**, un par membre, avec des filtres et des vues qui laissent le lecteur
  explorer ses propres questions.
- Afficher **la population derrière chaque chiffre** : qui, quelle année, combien de répondants.
- S'appuyer sur les données **2026** et, en option et quand c'est possible, comparer avec **2025**.

## Thèmes et exemples de commanditaires

Chaque groupe choisit **un thème** et **un commanditaire**.

| Thème | Exemples de commanditaires |
|---|---|
| IA | Direction de l'innovation d'une grande banque française ; ESN qui équipe ses développeurs d'assistants de code ; DINUM (outils d'IA pour l'administration) ; Hub France IA |
| Travail | Numeum ; France Travail ; DRH d'une ESN de 3 000 personnes ; start-up de Station F qui recrute ses premiers développeurs |
| Salaires | Apec ; cabinet de recrutement tech parisien ; direction des rémunérations d'un grand groupe français ; ESN qui révise sa grille salariale |
| Technologies | OPCO Atlas ; école d'ingénieurs qui révise son programme ; organisme de formation data/IA ; DINUM et son catalogue de logiciels libres |

## Données

- **Enquête 2026** : archive officielle de Stack Overflow sur GitHub (`StackExchange/Survey`, dossier
  `packages/archive/2026`) : `survey_results_public.csv` (réponses) et `survey_results_schema.csv` (questions).
  Le fichier est stocké avec Git LFS (~120 Mo) : le télécharger via
  `https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2026/survey_results_public.csv`,
  jamais via le lien « raw », qui ne renvoie qu'un pointeur LFS.
- **Enquête 2025** (optionnelle) : même archive, dossier `packages/archive/2025` (`results.csv`, `schema.csv`, questionnaire).
- **Résultats officiels** : survey.stackoverflow.co/2026 (et /2025).
- **Les données ne sont jamais commitées** : le projet les télécharge lui-même.

## Trois exigences de rigueur

1. Chaque chiffre indique sa population : qui, quelle année, combien de répondants.
2. Toute comparaison 2026 / 2025 repose sur une **harmonisation explicite** des questions et des réponses entre les
   deux années, écrite dans le dépôt.
3. Les répondants sont des **volontaires** d'une enquête en ligne : le dire, et ne jamais présenter une part comme
   la part de tous les développeurs.

## Travail en groupe

- Tout se fait sur GitHub, dans un dépôt créé par le groupe et **partagé avec l'enseignant dès le premier jour**.
- Le **socle commun** (reprise des données, population, logique partagée, tableau de bord principal) est construit
  ensemble sur `main`.
- Chaque **axe** vit ensuite sur sa propre branche, porté par un membre, avant d'être fusionné.
- L'historique du dépôt montre qui a fait quoi et **sert à la notation**.
- Chaque membre doit pouvoir expliquer **toute l'app**, pas seulement son axe.

## Architecture technique à documenter

Le groupe documente dans le dépôt :

- les fonctionnalités principales ;
- pour chacune, les fichiers et fonctions qui la portent ;
- le flux des données, du fichier brut aux vues ;
- ce qui est mis en cache et ce qui est gardé dans la session.

Le sujet propose une forme possible (socle commun, tableau de bord principal, cinq axes), mais ce n'est pas un modèle
à recopier. **L'architecture est le premier document que lit le jury.**

## Les étapes

1. S'approprier le sujet : explorer le jeu 2026, sa documentation et les résultats officiels.
2. Cadrer : commanditaire, message du tableau de bord, cinq axes et leurs responsables, maquette.
3. Concevoir l'architecture technique : fonctionnalités, fichiers, flux de données, cache, données de session.
4. Construire le socle commun : chargement, population, logique partagée, tableau de bord principal.
5. Approfondir : un axe par membre.
6. Vérifier et documenter : population affichée partout, reproductibilité, choix expliqués.
7. Bonus : déployer l'app en ligne.

## Exigences non négociables

- Tout le travail est sur GitHub, dans un dépôt du groupe partagé avec l'enseignant ; chaque membre y contribue.
- L'app tourne depuis un **clone neuf** avec les commandes données dans le README.
- L'architecture technique est documentée dans le dépôt.
- **L'analyse est séparée de l'interface.**
- Le tableau de bord principal porte un message ; chacun des cinq axes a ses propres filtres et vues
  (les pages Streamlit sont possibles).
- Chaque figure montre sa population.
- Chaque comparaison avec 2025 repose sur une harmonisation explicite.

## Soutenance (20 minutes)

- **Démo, 5 min**, par le groupe : le tableau de bord principal et son message, puis un axe exploré en direct.
- **Questions, 15 min** : chaque membre présente son axe, puis une partie de l'app tirée au hasard. Le jury vérifie
  les étapes dans l'historique du dépôt et demande une modification en direct.

## Notation

| Partie | Points |
|---|---|
| L'app | 15 |
| La soutenance | 5 |
| Bonus : déploiement en ligne | +3 |

Les deux notes portent un coefficient individuel. Le déploiement n'est pas enseigné dans le module : c'est un bonus.
