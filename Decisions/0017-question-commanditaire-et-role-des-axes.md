# 0017. Question du commanditaire précisée : solutions françaises, intérêt de la DINUM, rôle des axes 4 et 5

- **Date** : 2026-12-01
- **Statut** : Proposée
- **Auteur** : Alban121

## Contexte
Trois remarques de paulfvt dans [`remarques.md`](../remarques.md) restaient ouvertes la veille du rendu :
R1 (la DINUM pilote le numérique de
l'État, mais seuls 21 répondants en France déclarent travailler dans le secteur public),
R2 (la question parle de solutions « françaises
et européennes », alors que la décision [0004](0004-populations-comparees.md) ne suit que des solutions françaises) et
R4 (les axes 4 et 5 sont peu
rattachés à la question). Cette décision précise les décisions [0003](0003-theme-commanditaire-message.md) (question
du commanditaire) et [0005](0005-six-axes-analyse.md) (rôle des axes), sans les remplacer : le thème, le
commanditaire, les populations et les axes ne changent pas. La formulation du message du tableau de bord est traitée
à part (décision 0015, proposée).

## Décision
- **Question du commanditaire** : « Les développeurs en France sont-ils prêts à adopter des **solutions
  françaises**, et où faut-il pousser ? » (« et européennes » est retiré).
- **Pourquoi la DINUM s'y intéresse** : elle ne cherche pas à mesurer ses propres agents. Elle promeut un écosystème
  (Mistral, OVHcloud, Scaleway, les logiciels libres) et a besoin de savoir s'il existe en France une **base de
  développeurs qui le pratique déjà** : c'est le vivier des prestataires, des éditeurs et des recrues de l'État.
- **Rôle des axes 4 et 5** :
  - axe 4 (écosystème Microsoft et logiciels libres) : la DINUM promeut aussi les logiciels libres ; l'axe mesure le
    vivier de compétences sur le libre face aux outils Microsoft, en France et en Europe de l'Ouest ;
  - axe 5 (réticences envers l'IA) : il dit sur quel argument promouvoir une IA française (Mistral). L'argument
    habituel, la souveraineté et la protection des données, ne vise pas le frein qui distingue la France : la
    confidentialité est citée par 10,2 % des répondants en France contre 13,5 % en Europe de l'Ouest, sans écart net.
    Les raisons qui pèsent nettement plus en France sont l'éthique (19,6 % contre 15,0 %) et l'environnement
    (18,7 % contre 10,2 %) (`AIAvoid`, 2026, n = 551 et 4 111, intervalles de Wilson à 95 % disjoints). La sobriété
    des modèles et la transparence répondent mieux à ces freins.

## Fonctionnement
- La question à jour est reprise dans le `README.md`. La décision 0003 et le dossier
  `docs/proposition-sujet-dinum.md` gardent la formulation d'origine, comme trace du choix du 2026-11-27.
- Aucun calcul ni aucun chiffre ne change. Les pages des axes 4 et 5 contiennent déjà une phrase qui les rattache à
  la DINUM ; elles ne sont pas modifiées.
- `remarques.md` : R1, R2 et R4 passent au statut « Traitée par 0017 ».

## Raisons
- **« Françaises » seulement** : les données vont dans ce sens. Le cloud européen non français est **moins**
  utilisé en France : Hetzner (allemand) est cité par 5,2 % des répondants en France contre 12,9 % en Europe de
  l'Ouest (`CloudPlatHaveWorkedWith`, 2026, n = 363 et 3 106). La préférence observée est française, pas
  européenne ; l'axe 3 montre Hetzner comme repère pour le dire.
- **Vivier plutôt qu'agents publics** : 21 répondants du secteur public en France, c'est trop peu pour parler des
  développeurs de l'État (sous le seuil de 30 de la décision [0008](0008-seuil-effectif-minimal.md)). En revanche, la
  DINUM achète des prestations et recrute dans l'ensemble du marché : l'usage par tous les répondants en France est
  la bonne mesure. L'axe 6 regroupe public, recherche et enseignement (56 répondants) pour ceux qui veulent le
  regarder à part.
- **Option écartée** : ajouter des solutions européennes (Hetzner, etc.) à la liste de la décision 0004. Elle
  aurait demandé de refaire les calculs de plusieurs axes la veille du rendu, pour un résultat qui contredit la
  question au lieu d'y répondre.

## Conséquences
- À l'oral, la réponse à « pourquoi la DINUM ? » est celle de cette décision : un écosystème à faire adopter, et un
  vivier à mesurer.
- Si le groupe veut un jour suivre des solutions européennes, il faut une nouvelle décision qui modifie la 0004.
