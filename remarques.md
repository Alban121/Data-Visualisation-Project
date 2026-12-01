# Remarques du groupe

Ce fichier rassemble les remarques des membres sur le projet : critiques, doutes, points à trancher. Une remarque
n'est pas une décision : quand elle est réglée, on écrit la décision dans [`Decisions/`](Decisions/README.md) et on
passe la remarque au statut « Traitée », avec le lien vers la décision.

## Format

Une section par remarque, la plus récente en bas, numérotée à la suite (R1, R2…). On n'efface jamais une remarque.

```markdown
### RN. Titre court

- **Date** : AAAA-MM-JJ
- **Auteur** : pseudo GitHub
- **Concerne** : décision, fichier ou axe visé
- **Statut** : Ouverte | Traitée par NNNN | Écartée (raison)

La remarque, avec les faits ou chiffres qui la justifient, et une proposition de correction.
```

## Remarques

### R1. Le commanditaire DINUM colle mal à la population étudiée

- **Date** : 2026-11-27
- **Auteur** : paulfvt
- **Concerne** : [0003](Decisions/0003-theme-commanditaire-message.md)
- **Statut** : Traitée par [0017](Decisions/0017-question-commanditaire-et-role-des-axes.md)

La DINUM pilote le numérique de l'État, mais seuls 21 répondants français déclarent travailler dans le secteur public
(`Industry == "Government"`, 2026). Le message porte sur l'ensemble des répondants en France, surtout du privé. La
décision 0003 dit que la DINUM « peut agir sur l'adoption » sans expliquer ce qu'elle fera d'un résultat sur des
développeurs qui ne sont pas les siens. C'est la question la plus probable du jury.

Proposition : soit reformuler la question (la DINUM veut savoir si l'écosystème qu'elle promeut, Mistral, OVHcloud,
le libre, dispose d'une base de développeurs en France, vivier de recrutement et de prestataires pour l'État), soit
écrire cette justification dans une nouvelle décision qui précise la 0003.

### R2. Flou entre solutions « françaises » et « européennes »

- **Date** : 2026-11-27
- **Auteur** : paulfvt
- **Concerne** : [0003](Decisions/0003-theme-commanditaire-message.md), [0004](Decisions/0004-populations-comparees.md)
- **Statut** : Traitée par [0017](Decisions/0017-question-commanditaire-et-role-des-axes.md)

La question du commanditaire parle de solutions « françaises et européennes », mais la décision 0004 ne suit que des
solutions françaises (OVHcloud, Scaleway, Mistral AI, Mistral Vibe). Les solutions européennes non françaises vont
dans l'autre sens : Hetzner (allemand) est utilisé par 5,2 % des répondants en France contre 12,9 % en Europe de
l'Ouest (`CloudPlatHaveWorkedWith`, 2026, n = 363 et 3 106). Le jury peut demander pourquoi Hetzner n'apparaît pas.

Pas grave pour les chiffres, mais incohérent. Proposition : soit reformuler la question en « solutions françaises »,
soit ajouter les solutions européennes à la liste et dire dans le message que la préférence est française, pas
européenne.

### R3. Seuil d'effectif minimal à fixer avant d'écrire le code

- **Date** : 2026-11-27
- **Auteur** : paulfvt
- **Concerne** : [0005](Decisions/0005-six-axes-analyse.md), axes 2, 3 et 6
- **Statut** : Traitée par [0008](Decisions/0008-seuil-effectif-minimal.md)

Les effectifs par question sont corrects (363 à 670 en France), mais les utilisateurs des solutions françaises sont
peu nombreux en France en 2026 : 137 pour Mistral, 72 pour OVHcloud, 50 pour Mistral Vibe. Dès qu'un filtre croise
ces groupes avec l'expérience, la taille d'entreprise ou le secteur (axe 6 surtout), on tombe sous 30 répondants, et
l'app affichera des parts calculées sur quelques personnes.

Proposition : écrire une décision sur un seuil (par exemple n ≥ 30) et sur ce que l'app fait en dessous (masquer ou
signaler), puis le coder une seule fois dans le module d'analyse partagé.

### R4. Les axes 4 et 5 sont peu liés à la question du commanditaire

- **Date** : 2026-11-27
- **Auteur** : paulfvt
- **Concerne** : [0005](Decisions/0005-six-axes-analyse.md), axes 4 et 5
- **Statut** : Traitée par [0017](Decisions/0017-question-commanditaire-et-role-des-axes.md)

L'axe 4 (écosystème Microsoft face au libre) compare des technologies qui ne sont pas françaises (PostgreSQL, PHP) :
il parle d'indépendance vis-à-vis de Microsoft, pas d'adoption de solutions françaises. L'axe 5 (réticences envers
l'IA) n'est rattaché au sujet que par l'argument environnemental. Les deux sont défendables, mais le jury peut
demander ce qu'ils apportent à la DINUM.

Proposition : rattacher explicitement chaque axe à la question (par exemple, axe 4 : « le libre est-il un terrain
plus favorable aux solutions françaises ? »), dans la décision 0005 ou une décision qui la précise.

### R5. Deux décisions numérotées 0003

- **Date** : 2026-11-27
- **Auteur** : paulfvt
- **Concerne** : branche `cadrage/sujet-esn-numeum-LindaMinet`
- **Statut** : Écartée (la branche `cadrage/sujet-esn-numeum-LindaMinet` n'a pas été fusionnée et reste en archive : il n'y a qu'une 0003 sur `main`)

La branche du sujet ESN contient elle aussi une décision `0003` au statut « Acceptée ». Si elle était fusionnée telle
quelle, elle entrerait en conflit avec la 0003 de `main` (sujet DINUM). Proposition : ne pas fusionner cette branche,
la garder comme archive, comme `cadrage/sujet-delegation-ia-paulfvt`, puisque la 0003 de `main` cite les deux.

### R6. La décision 0010 dit que la répartition par expérience est « proche » entre la France et l'Europe de l'Ouest

- **Date** : 2026-12-01
- **Auteur** : paulfvt
- **Concerne** : [0010](Decisions/0010-axe5-definitions.md), axe 5
- **Statut** : Traitée par [0010](Decisions/0010-axe5-definitions.md) (chiffres corrigés dans la 0010 : la décision elle-même ne change pas)

Dans ses raisons, la décision 0010 écrit que la répartition par expérience est proche entre les deux zones. Les
répondants français à `AIAvoid` sont en fait un peu plus juniors : 13,3 % ont 0 à 2 ans d'expérience contre 8,8 %
en Europe de l'Ouest, et 19,8 % ont 21 ans et plus contre 27,3 % (2026, répondants dont l'expérience est connue).
La conclusion ne change pas : à expérience égale, la France reste en dessous dans chaque tranche, et la
repondération ne fait passer la part française qui n'évite pas l'IA que de 25 % à 27 %, contre 39 %. Le calcul est
dans la section 3 de `notebooks/axe5_reticences_ia.ipynb`, et le brief de l'axe est déjà corrigé.

Proposition : à la prochaine décision qui touche l'axe 5, remplacer « proche » par ces chiffres ; d'ici là, le
brief et le notebook font foi.
