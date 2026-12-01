# 0011. Axe 1 (IA générative) : indicateurs, filtres et comparaison 2025 reportée

- **Date** : 2026-11-30
- **Statut** : Proposée
- **Auteur** : LuanaDeduit

## Contexte
L'axe 1 de la décision [0005](0005-six-axes-analyse.md) compare Mistral AI aux fournisseurs de modèles américains
(OpenAI, Anthropic, Google…). La question 2026 est : « Quels fournisseurs de modèles d'IA avez-vous utilisés au
travail l'an dernier ? Lesquels voulez-vous utiliser l'an prochain ? ». Plusieurs choix de calcul changent les
chiffres affichés.

## Décision
- **Usage** : part des répondants de la zone ayant répondu à `LLMHaveWorkedWith` qui citent le fournisseur.
- **Envie** : même calcul sur `LLMWantToWorkWith`, avec son propre dénominateur.
- **Fidélité** : parmi les répondants qui ont répondu aux deux questions et utilisé le fournisseur, la part qui le
  cite à nouveau. C'est `LLMAdmired` (intersection « utilisé et voulu », publiée par Stack Overflow) rapporté aux
  utilisateurs.
- **Attrait** : parmi les répondants qui ont répondu aux deux questions et n'ont pas utilisé le fournisseur, la part
  qui veut l'utiliser.
- **À la place ou en plus** : parmi les utilisateurs du fournisseur, la part qui utilise aussi au moins un
  fournisseur américain (OpenAI, Anthropic, Google AI, Microsoft, Meta AI, xAI).
- **Écart France / Europe** : un rapport n'est écrit dans un titre que si les intervalles de confiance à 95 %
  (Wilson) ne se chevauchent pas, comme pour l'axe 2.
- **Filtres** : fournisseur mis en avant (Mistral AI par défaut), zone des vues détaillées (France par défaut),
  tranche d'expérience professionnelle (vide = tout le monde), avec un bouton de remise à zéro.
- **Pas de comparaison avec 2025 dans cette première version.**

## Fonctionnement
Calculs dans `so_app/llm.py` (`usage_and_intent`, `loyalty`, `alongside_us_vendors`, `key_figures`), figures dans
`so_app/llm_charts.py`, page `pages/1_IA_generative.py`, tests dans `tests/test_llm.py`. Les filtres sont gardés
dans `st.session_state["axe1_filters"]` et remis à zéro par le compteur `axe1_filters_version` (même technique que
l'axe 2 et l'app Olist du cours).

## Raisons
- **Dénominateur par question** : en France, 419 répondants ont dit quels fournisseurs ils ont utilisés, mais
  seulement 294 lesquels ils veulent. Diviser par tous les répondants français sous-estimerait toutes les parts.
- **Fidélité rapportée aux utilisateurs** : `LLMAdmired` brut mélange la taille du fournisseur et sa fidélité.
  Vérifié sur les données : pour Mistral AI, « utilisé et voulu » donne exactement le même effectif que
  `LLMAdmired` (281 répondants en France et Europe de l'Ouest).
- **Attrait** : un fournisseur peu utilisé peut quand même attirer ; c'est ce qui intéresse la DINUM pour savoir
  où pousser.
- **« En plus » plutôt que « à la place »** : c'est la seconde moitié du message du tableau de bord
  ([0003](0003-theme-commanditaire-message.md)), à démontrer sur les modèles d'IA.
- **Un seul filtre de profil (expérience)** : version minimale de l'axe ; d'autres filtres pourront être ajoutés.
- **2025 reportée** : la décision 0005 prévoit une comparaison à harmoniser. Elle demande de vérifier dans le
  questionnaire 2025 que la question et la liste des fournisseurs sont comparables, puis d'écrire la correspondance
  dans `docs/HARMONISATION.md`. Ce travail n'est pas fait : aucune comparaison n'est affichée en attendant.

## Conséquences
- Résultats 2026 (tous répondants) : Mistral AI est utilisé par 32,7 % des répondants en France (n = 419) contre
  13,0 % en Europe de l'Ouest (n = 3 400), soit 2,5 fois plus ; 97 % de ses utilisateurs en France (n = 137)
  utilisent aussi un modèle américain ; 66 % veulent le garder (73 sur 110), contre 84 % pour Anthropic et 50 %
  pour OpenAI.
- La comparaison 2025 reste à faire par une nouvelle décision, avec `docs/HARMONISATION.md`.
- La liste des fournisseurs américains est une constante de `so_app/llm.py` (`US_VENDORS`) : la changer modifie la
  vue « À la place ou en plus ? ».
