# 0003. Thème, commanditaire et message du tableau de bord

- **Date** : 2026-11-27
- **Statut** : Acceptée
- **Auteur** : Alban121

## Contexte
Le sujet demande de choisir un thème (IA, Travail, Salaires ou Technologies), un commanditaire du marché français et
un message pour le tableau de bord principal. Trois propositions ont été étudiées le 2026-11-27 : la satisfaction des
développeurs en ESN pour Numeum (branche `cadrage/sujet-esn-numeum-LindaMinet`), la délégation des tâches à l'IA pour
France Travail (branche `cadrage/sujet-delegation-ia-paulfvt`) et l'usage des technologies françaises pour la DINUM
(branche `cadrage/sujet-dinum-souverainete-Alban121`). Le choix a été fait en groupe, en présentiel.

## Décision
- **Thème** : Technologies.
- **Commanditaire** : la DINUM (direction interministérielle du numérique).
- **Question du commanditaire** : « Les développeurs en France sont-ils prêts à adopter des solutions françaises et
  européennes, et où faut-il pousser ? »
- **Message du tableau de bord** : « En France, les développeurs qui ont répondu utilisent 2,5 fois plus Mistral que
  leurs voisins d'Europe de l'Ouest, et 6 fois plus OVHcloud. Mais presque toujours en complément des solutions
  américaines, pas à leur place. »

## Fonctionnement
Le tableau de bord principal porte ce message et le chiffre sur lequel il repose, avec sa population (France et
Europe de l'Ouest, année, effectif). Les chiffres de départ et les vérifications sont dans
[`docs/proposition-sujet-dinum.md`](../docs/proposition-sujet-dinum.md). Ils seront recalculés par le socle commun.

## Raisons
- **Le résultat est propre à la France** : Mistral est utilisé par 32,7 % des répondants en France contre 13,0 % en
  Europe de l'Ouest (2026, n = 419 et 3 400) ; OVHcloud par 19,8 % contre 3,3 % (n = 363 et 3 106).
- **Il est confirmé en 2025**, sur un échantillon indépendant : Mistral 32,7 % contre 12,0 % (n = 591 et 4 254).
- **Il tient à profil égal** : à expérience et métier égaux, l'écart sur Mistral reste d'environ 19 points.
- **Le message est nuancé et utile** : 96 % des utilisateurs français de Mistral utilisent aussi un modèle américain.
  La DINUM peut agir sur l'adoption (catalogue de logiciels libres, outils d'IA pour l'administration).
- Options écartées :
  - **ESN / Numeum** : résultat propre à la France, mais il repose sur 92 salariés d'ESN et ne peut pas être vérifié
    en 2025 (pas de catégorie équivalente dans `Industry`).
  - **Délégation à l'IA / France Travail** : idée originale et effectifs solides, mais le résultat est le même dans
    toute l'Europe de l'Ouest et les questions n'existent pas en 2025.

## Conséquences
- Les répondants sont des volontaires : l'app parle de « répondants », jamais de « développeurs français » en général.
- L'enquête montre des usages, pas leurs causes (prix, langue, consigne de l'employeur) : le message ne doit pas
  affirmer de cause.
- La comparaison 2025 / 2026 sur l'IA demande une harmonisation (« modèles » en 2025, « fournisseurs » en 2026), à
  écrire dans `docs/HARMONISATION.md`.
- Décisions encore à prendre : seuil d'effectif minimal, harmonisation 2025 / 2026, attribution des axes aux membres.
