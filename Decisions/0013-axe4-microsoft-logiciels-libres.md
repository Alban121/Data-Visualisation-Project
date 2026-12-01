# 0013. Usages de l'écosystème Microsoft et des logiciels libres

- **Date** : 2026-11-30
- **Statut** : Proposée
- **Auteur** : SachaKefif

## Contexte

L'axe 4 compare l'usage des langages, des bases de données et des technologies web en France et en Europe de
l'Ouest. Pour la DINUM, la diffusion des outils libres renseigne sur les compétences déjà présentes parmi les
répondants, un premier repère pour les choix d'accompagnement du logiciel libre.
[Décision 0005](0005-six-axes-analyse.md) · [Remarque R4](../remarques.md#r4-les-axes-4-et-5-sont-peu-liés-à-la-question-du-commanditaire)

## Décision

Suivre C#, Microsoft SQL Server et ASP.NET Core comme points d'entrée dans l'écosystème Microsoft. Les comparer
à une sélection de solutions libres de la même famille. Proposer les parts d'usage dans chaque zone, les co-usages
de deux outils en 2026 et la comparaison 2025 / 2026 sur les modalités communes.

## Fonctionnement

- `so_app/microsoft.py` définit les familles, les libellés de réponse et les colonnes par année. Le dénominateur est
  le nombre de répondants qui ont déclaré au moins un outil utilisé dans la famille après application des filtres.
- Le cache des enquêtes accepte une sélection de colonnes. L'axe 4 ne charge que les cinq colonnes nécessaires par
  édition, ce qui réduit la mémoire utilisée lors de la comparaison des deux années. L'accueil demande également
  les seules colonnes nécessaires à ses deux indicateurs.
- Le co-usage répartit ces répondants selon quatre réponses possibles pour la paire choisie. Ils peuvent citer les
  deux outils, seulement l'un d'eux ou aucun des deux. Les autres outils déclarés restent possibles dans chaque cas.
- La page ouvre les bases de données, tous profils d'expérience, avec PostgreSQL pour le co-usage et la France pour
  la comparaison historique. Le filtre d'expérience vaut pour les trois vues. Les deux zones restent visibles dans
  les vues 2026. Le bouton de réinitialisation remet tous ces choix à leur valeur par défaut.
- Le seuil proposé dans la décision 0008 signale les faibles effectifs. Les parts des groupes sans réponse sont
  indisponibles. L'effectif est donné pour chaque zone et année.
  [Harmonisation](../docs/HARMONISATION.md) · [Décision 0008](0008-seuil-effectif-minimal.md)

## Raisons

Une comparaison par famille garde le même dénominateur pour les outils d'une vue. Le co-usage donne un aperçu du
recouvrement que les parts par outil laissent invisible, puisqu'un répondant peut déclarer plusieurs outils. Les
modalités retenues sont présentes dans les deux exports. C# et ASP.NET Core illustrent aussi le chevauchement entre
l'écosystème Microsoft et l'open source. [ASP.NET](https://dotnet.microsoft.com/en-us/apps/aspnet) ·
[Compilateur C# Roslyn](https://github.com/dotnet/roslyn)

## Conséquences

Les résultats éclairent les choix d'accompagnement de la DINUM à l'échelle de l'échantillon. Ils mesurent des usages
déclarés. Le questionnaire ne précise ni le projet dans lequel deux outils sont utilisés, ni si une organisation a
migré de l'un vers l'autre.
