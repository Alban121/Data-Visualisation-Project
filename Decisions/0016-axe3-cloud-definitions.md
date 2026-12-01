# 0016. Axe 3 (cloud : OVHcloud et Scaleway) : indicateurs, groupes de profils, filtres et absence de 2025

- **Date** : 2026-12-01
- **Statut** : Proposée
- **Auteur** : Alban121, pour jerrywng (porteur de l'axe 3). Décision rédigée après coup à partir de son code
  (`so_app/cloud.py`, `so_app/cloud_charts.py`, `pages/3_Cloud_FR_vs_US.py`) ; à valider par jerrywng.

## Contexte
L'axe 3 de la décision [0005](0005-six-axes-analyse.md) compare l'usage des clouds français (OVHcloud, Scaleway) à
celui des grands fournisseurs américains, en France et en Europe de l'Ouest (décision
[0004](0004-populations-comparees.md)). Le code de l'axe a été fusionné (PR #9) sans décision écrite. Plusieurs choix
changent pourtant les chiffres : quelles plateformes suivre, quel dénominateur, comment lire « utiliser un cloud
français et un cloud américain », et comment regrouper les profils pour garder des effectifs suffisants en France.

## Décision
- **Questions** : `CloudPlatHaveWorkedWith` (usage l'an dernier) et `CloudPlatWantToWorkWith` (envie pour l'an
  prochain), deux questions à choix multiple.
- **Plateformes suivies** : OVHcloud et Scaleway (françaises), AWS, Microsoft Azure et Google Cloud (américaines),
  et Hetzner Cloud (allemand) comme repère européen non français.
- **Dénominateur** : les répondants de la zone qui ont répondu à la question concernée. L'usage et l'envie ont donc
  des dénominateurs différents. La vue « envie selon l'usage passé » ne garde que ceux qui ont répondu aux deux.
- **Cloud français** : a coché OVHcloud **ou** Scaleway (compté une fois). **Cloud américain** : a coché AWS, Azure
  **ou** Google Cloud.
- **Co-usage** : parmi les utilisateurs d'un cloud français, part qui utilise aussi un cloud américain.
- **Écosystème** : chaque répondant est rangé dans un seul des quatre groupes : français sans américain, français et
  américain, américain sans français, aucun des cinq. D'autres fournisseurs peuvent apparaître dans chaque groupe.
- **Filtres** (barre latérale, s'appliquent à toute la page) : expérience professionnelle (tranches du socle), taille
  d'organisation en 4 groupes (indépendant, moins de 100, 100 à 999, 1 000 et plus), rôle en 8 groupes. Plusieurs
  valeurs d'un filtre se combinent en OU, des filtres différents en ET.
- **Incertitude** : intervalles de Wilson à 95 %, affichables à la demande. Sous 30 répondants (décision
  [0008](0008-seuil-effectif-minimal.md)), le chiffre est signalé « small sample ».
- **Pas de comparaison avec 2025.**

## Fonctionnement
- Calculs dans `so_app/cloud.py` : `add_profile_columns` (groupes de profils et indicateurs `HasFrenchCloud`,
  `HasUSCloud`), `filter_respondents`, `platform_shares`, `french_adoption`, `french_cloud_cooccurrence`,
  `ecosystem_distribution`, `have_vs_want`, `paired_intentions`, `profiles_by_zone`, `question_populations`,
  `regional_gaps`, et les phrases de titre `co_use_insight`, `paired_interest_insight`, `profile_insight`.
- Figures dans `so_app/cloud_charts.py` (matplotlib, plus un graphique Vega-Lite avec infobulles,
  `adoption_hover_chart`). Chaque figure peut être téléchargée en PNG avec les filtres actifs écrits dessus.
- Page `pages/3_Cloud_FR_vs_US.py` : 4 chiffres clés, puis 5 onglets (adoption, écosystème, envie, profils,
  méthode). Tests dans `tests/test_cloud.py` (14 tests).
- Cache : la page met en cache la lecture de l'enquête et l'ajout des colonnes de profil (`load_profiles`, avec
  `@st.cache_data`). Les calculs suivent les filtres.
- Session : `axe3_filters` (valeurs choisies), `axe3_filters_version` (compteur du bouton de remise à zéro, dans la
  clé de chaque widget).

## Chiffres vérifiés (2026, sans filtre)
Recalculés avec les fonctions de `so_app/cloud.py` le 2026-12-01.

| | France (n = 363) | Europe de l'Ouest (n = 3 106) |
|---|---|---|
| OVHcloud | 19,8 % | 3,3 % |
| Scaleway | 8,8 % | 1,4 % |
| Au moins un cloud français | 23,7 % (86) | 4,3 % (134) |
| Hetzner Cloud (DE) | 5,2 % | 12,9 % |
| AWS | 31,4 % | 35,3 % |
| Microsoft Azure | 16,0 % | 25,0 % |
| Google Cloud | 19,8 % | 20,3 % |

- **Co-usage** : en France, 58 % des utilisateurs d'un cloud français utilisent aussi AWS, Azure ou Google Cloud
  (50 sur 86) ; 42 % n'en citent aucun. En Europe de l'Ouest : 70 % (94 sur 134).
- **Envie** (répondants aux deux questions, France, n = 274) : 63 % des utilisateurs d'OVHcloud veulent continuer
  (39 sur 62), contre 3 % des non-utilisateurs (7 sur 212).

## Raisons
- **Hetzner en repère** : il montre que l'avance française ne vient pas d'un goût général pour les clouds
  européens. Hetzner est plus utilisé en Europe de l'Ouest qu'en France (voir la remarque R2).
- **« Cloud français » en union** : Scaleway seul compte 32 utilisateurs en France ; l'union garde des groupes
  au-dessus de 30 plus souvent quand on filtre.
- **Quatre groupes exclusifs pour l'écosystème** : ils montrent en une barre la part de remplacement apparent
  (français sans américain) et de complément (français et américain), sans double comptage.
- **Envie selon l'usage passé** : comparer l'envie de deux populations différentes ferait croire à une tendance ;
  croiser les mêmes répondants distingue la fidélité et l'attrait sur de nouveaux utilisateurs.
- **Pas de 2025** : la comparaison demanderait une harmonisation des listes de plateformes, non faite.

## Limites
- Usage déclaré, pas part de marché ni conformité souveraine. Le co-usage ne dit pas si un fournisseur en a remplacé
  un autre.
- La page est en anglais, alors que les autres pages sont encore en français (passage de l'app en anglais prévu).
- `wilson_interval` et `filter_respondents` étaient redéfinis dans `so_app/cloud.py`. Depuis la PR #15 (décision
  0014), ils viennent du socle (`so_app/stats.py`, `population.filter_by_selections`), sans changement de chiffre.
  Les groupes de taille d'organisation et les tranches d'expérience restent traduits en anglais dans le module.
- La page utilise `use_container_width`, que Streamlit annonce comme déprécié : avertissements dans le terminal,
  sans effet sur l'affichage avec la version figée dans `uv.lock`.

## Conséquences
- Si la liste des plateformes (0004) ou le seuil (0008) changent, les chiffres ci-dessus sont à recalculer.
- jerrywng valide ou corrige cette décision ; elle passe alors au statut « Acceptée ».
