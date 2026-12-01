# 0008. Seuil d'effectif minimal : 30 répondants

- **Date** : 2026-11-27
- **Statut** : Acceptée
- **Auteur** : LindaMinet

## Contexte
La remarque [R3](../remarques.md) signale que les filtres font vite tomber les groupes sous quelques dizaines de
répondants (Mistral Vibe : 50 utilisateurs en France ; OVHcloud : 72). Une part calculée sur 10 personnes peut
varier de 10 points si une seule personne change de réponse.

## Décision
Une part est affichée normalement si elle repose sur **au moins 30 répondants** (le dénominateur). En dessous, elle
reste affichée mais signalée comme fragile : texte « chiffre fragile » sous la figure et barre hachurée ou grisée.
Aucun chiffre n'est caché, pour que le lecteur voie ce que le filtre a produit.

## Fonctionnement
Le seuil est la constante `MIN_N` de `so_app/population.py`. `is_reliable(n)` dit si un effectif l'atteint ;
`Population.caption()` ajoute l'avertissement. Chaque axe utilise ces deux fonctions : le seuil n'est codé qu'une fois.

## Raisons
- Avec n = 30 et une part de 50 %, l'intervalle de confiance à 95 % fait déjà ±18 points : en dessous, l'écart entre
  deux groupes n'est presque jamais interprétable.
- Signaler plutôt que masquer : un filtre qui « vide » une figure sans explication est déroutant, et le jury demande
  des modifications en direct.
- Option écartée : masquer sous le seuil (perte d'information, interface qui semble cassée).

## Conséquences
- À valider par le groupe : si le seuil change, seule la constante `MIN_N` est modifiée, par une nouvelle décision.
- Acceptée par le groupe ; la remarque R3 est au statut « Traitée par 0008 ».
