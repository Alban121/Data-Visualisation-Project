# 0004. Populations comparées : France et Europe de l'Ouest

- **Date** : 2026-11-27
- **Statut** : Acceptée
- **Auteur** : Alban121

## Contexte
Le message du tableau de bord ([0003](0003-theme-commanditaire-message.md)) compare la France à ses voisins. Le sujet
exige que chaque chiffre affiche sa population. Il faut donc fixer une fois pour toutes ce que recouvrent « France »
et « Europe de l'Ouest », et quelles solutions sont considérées comme françaises.

## Décision
- **France** : `Country == "France"`.
- **Europe de l'Ouest** : Allemagne, Pays-Bas, Belgique, Royaume-Uni, Espagne, Italie, Suisse, Autriche, Irlande,
  Portugal, Luxembourg (France exclue). Libellés exacts de `Country` : `Germany`, `Netherlands`, `Belgium`,
  `United Kingdom of Great Britain and Northern Ireland`, `Spain`, `Italy`, `Switzerland`, `Austria`, `Ireland`,
  `Portugal`, `Luxembourg`.
- **Tous les statuts d'emploi** sont gardés (salariés, indépendants, étudiants…), car les questions techniques portent
  sur les outils utilisés, pas sur l'emploi.
- **Solutions françaises suivies** : OVHcloud et Scaleway (cloud), Mistral AI (modèles d'IA), Mistral Vibe (agent de
  code).

## Fonctionnement
Les listes vivent dans un seul module d'analyse du socle commun, que tous les axes importent. Pour chaque question, la
population est celle des répondants de la zone qui ont répondu à cette question : l'effectif change donc d'une
question à l'autre et il est affiché avec chaque chiffre. Les colonnes à choix multiples sont découpées sur `;` et
comparées à des modalités exactes.

## Raisons
- La liste de l'Europe de l'Ouest est la même que celle des deux autres propositions étudiées, ce qui a permis de
  comparer les sujets sur une base commune.
- Elle exclut les pays nordiques et ceux d'Europe centrale et de l'Est : on pourra l'élargir par une nouvelle décision
  si un axe le demande.
- Garder tous les statuts donne les effectifs les plus solides (363 à 670 répondants en France selon la question).

## Conséquences
- Changer la liste des pays modifie tous les chiffres : cela demande une nouvelle décision.
- La Belgique et la Suisse peuvent être isolées dans un axe, avec des effectifs faibles (115 à 203 répondants).
