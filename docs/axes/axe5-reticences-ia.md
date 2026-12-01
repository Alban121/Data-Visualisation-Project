# Axe 5 · Réticences envers l'IA : le brief

> Porté par paulfvt. Page : `pages/5_Reticences_IA.py`. Calculs : `so_app/reticences.py`. Figures :
> `so_app/reticences_charts.py`. Tests : `tests/test_reticences.py`. Définitions : décision 0010.
> Chiffres : enquête Stack Overflow 2026, tous statuts d'emploi, recalculés par le code du dépôt.

## En une phrase

**En France, les répondants évitent davantage l'IA que leurs voisins (seuls 24 % disent ne pas l'éviter, contre 39 %),
surtout par peur pour leurs compétences, par éthique et pour l'environnement ; mais 68 % de ceux qui citent une
réticence utilisent quand même l'IA.**

## Ce que nous savons

- **Observation.** 24,0 % des répondants en France disent ne pas éviter l'IA au travail ou à l'école (n = 551),
  contre 38,7 % en Europe de l'Ouest (n = 4 111). Les intervalles de confiance à 95 % ne se chevauchent pas
  (20,6–27,7 % contre 37,2–40,2 %).
- **Les raisons.** En France : peur de perdre ses compétences ou d'être remplacé 22,1 % (17,7 % en Europe de
  l'Ouest), raisons morales ou éthiques 19,6 % (15,0 %), raisons environnementales 18,7 % (10,2 %). Seuls l'éthique
  et l'environnement donnent un écart net (intervalles à 95 % disjoints) ; pour les compétences, les intervalles se
  chevauchent. La confidentialité et la sécurité ne pèsent pas plus en France : 10,2 % contre 13,5 %, sans écart net.
- **Ce n'est pas un effet de profils.** Les répondants français sont un peu plus juniors (13 % ont 0 à 2 ans
  d'expérience contre 9 % en Europe de l'Ouest ; 20 % ont 21 ans et plus contre 27 %). Mais à expérience égale, la
  France reste en dessous dans chaque tranche (par exemple 28 % contre 44 % entre 11 et 20 ans d'expérience).
  Repondérée avec la répartition d'expérience de l'Europe de l'Ouest, la part française passe de 25 % à 27 %
  (répondants dont l'expérience est connue), toujours loin des 39 %.
- **Réticence ne veut pas dire refus.** En France, 68 % des répondants qui citent une raison d'éviter l'IA déclarent
  quand même utiliser au moins un outil d'IA (283 sur 416). L'exception : les raisons morales ou éthiques, où une
  majorité n'utilise pas l'IA (46 % l'utilisent, 50 sur 108).
- **Les plus jeunes évitent le plus.** En France, la part qui n'évite pas l'IA monte avec l'expérience : 6 % entre 0
  et 2 ans (n = 70), 41 % au-delà de 21 ans (n = 104). Le même gradient existe en Europe de l'Ouest (17 % à 51 %).

## Ce que nous ne savons pas

- **Pourquoi** la France se distingue : l'enquête donne une raison déclarée, pas sa cause (culture, débat public,
  consigne de l'employeur, formation).
- **L'évolution** : la question n'existait pas en 2025.
- **Ce que veut dire « éviter »** pour chaque répondant : la plupart de ceux qui « évitent » utilisent quand même
  l'IA. La question mesure une réticence, pas un usage.
- **La représentativité** : les répondants sont des volontaires d'une enquête en ligne, pas l'ensemble des
  développeurs français.

## Ce que nous recommandons à la DINUM

Ne pas présenter l'IA comme un simple outil de productivité. Pour une IA française (Mistral), ne pas miser
d'abord sur la souveraineté et la protection des données : la confidentialité ne pèse pas plus en France
qu'ailleurs, alors que l'éthique et l'environnement pèsent nettement plus (décision 0017). La peur pour ses
compétences reste la raison la plus citée. Un discours sur la montée en compétences (l'IA ne
remplace pas le développeur) et sur la sobriété des modèles répond mieux à ces freins. Cibler en priorité les
profils juniors, les plus réticents. **Pour vérifier :** dans l'enquête 2027, la part française qui n'évite pas l'IA
se rapproche-t-elle de l'Europe de l'Ouest ?

## Les trois figures

1. **La comparaison principale** (« France ou Europe ? ») : chaque réponse, France à côté de l'Europe de l'Ouest.
2. **La nuance** (« Réticence et usage ») : ceux qui citent une réticence utilisent-ils quand même l'IA ? Oui, sauf
   pour les raisons éthiques.
3. **Le profil** (« Selon le profil ») : une réponse au choix, découpée par expérience, âge, statut d'emploi, taille
   d'organisation, métier ou salaire.

## Source et méthode

Stack Overflow Developer Survey 2026, colonnes `AIAvoid` (choix unique) et `AISelect` (choix multiples). France
contre Europe de l'Ouest (décision 0004). Chaque part est calculée sur les répondants qui ont répondu à la question.
Sous 30 répondants, un chiffre est signalé comme fragile (décision 0008).
