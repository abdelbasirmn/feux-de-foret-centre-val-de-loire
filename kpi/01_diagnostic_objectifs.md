# 01 — Diagnostic stratégique et objectifs SMART

> Questions analytiques : [docs/analyse/questions-collectives.md](../docs/analyse/questions-collectives.md). Chiffres : [calculs/resultats/](calculs/resultats/) (script [calculs/calculer_kpi.py](calculs/calculer_kpi.py)). Indicateurs : [02_fiches_indicateurs.md](02_fiches_indicateurs.md). Termes : [05_decisions_catalogue.md](05_decisions_catalogue.md) et le glossaire du projet.
> Ce fichier remplace les K1/K2 individuels (branches `TEMPLATE_*`) et l'ébauche collective d'Abdelbasir. Les anciennes recommandations R1, R2 et R3 du brouillon sont abandonnées au profit d'un **plan annuel en deux recommandations**.

## A. Diagnostic en quatre niveaux

| Niveau | Formulation | Statut | Pièce |
|---|---|---|---|
| Stratégie | Préparer le SDIS du Loiret à la saison des feux 2027. | **Établi** | Commande du SDIS 45 (été 2027 au moins aussi chargé que 2026). |
| Enjeu | Le budget ne permet pas de renforcer tout le département toute l'année, et le seuil actuel se trompe dans les deux sens (alertes sans feu, feux un jour d'indice bas). | **Établi** | Commande (« le seuil actuel ne nous convient pas », budget limité). |
| Objectif | Mettre les équipes au bon endroit les jours où l'indice dit que ça peut partir, toute l'année, pour moins de 0,05 % du budget. | **Supposé** | La commande pose les questions, pas le critère de réussite. |
| Action | Un plan annuel : patrouille **avant l'été** quand l'IFM prévu atteint 11,2 ; **l'été**, 2 équipes prépositionnées dans les communes boisées les jours de niveau 2 Météo des forêts. | **Supposé** | Méthode de l'équipe, chiffrée sur 15 saisons BDIFF × IFM Copernicus. |

### Ce que montrent les données (mesuré, 15 saisons couvertes, 163 feux, 1 229 ha)

1. **Un quart des feux part hors saison.** 41 feux sur 163 (25 %) et 146 ha (12 %) partent avant le 4 juin ou après le 1er octobre, quand Météo des forêts ne publie rien ([01_saisons.csv](calculs/resultats/01_saisons.csv)). La surveillance existante (PDPFCI Loiret 2026-2035) ne couvre que les week-ends du 14 juin au 14 septembre. Personne n'est dehors au printemps.
2. **L'été, l'indice suffit mais les moyens sont trop dispersés.** 122 feux et 1 083 ha l'été. Les 121 communes qui ont au moins 500 ha de forêt (37 % des communes, 86 % de la forêt) portent 78 % des hectares d'été ([05_ete_variantes.csv](calculs/resultats/05_ete_variantes.csv), [06_ete_zone.csv](calculs/resultats/06_ete_zone.csv)).
3. **Les grands feux font les hectares.** 24 feux de 10 ha ou plus = 82 % des hectares ([07_plan_annuel.csv](calculs/resultats/07_plan_annuel.csv)). Un indicateur en nombre de feux passe à côté de l'enjeu.
4. **Un jour de patrouille est 7 fois plus à risque qu'un jour ordinaire.** Hors saison, un jour avec IFM ≥ 11,2 a 6,8 % de chances d'avoir un feu, contre 1,0 % pour un jour hors saison quelconque ([03_avant_ete_variantes.csv](calculs/resultats/03_avant_ete_variantes.csv)).

### Hypothèse stratégique et verdict

**H1 — Un seul seuil toute l'année ne marche pas.**
- *Confirmée si* : le seuil d'été rate la plupart des feux de printemps, et le seuil de printemps déclenche trop de jours l'été.
- *Verdict : confirmée.* Au seuil d'été (21,3), seuls 7 feux hors saison sur 41 sont attrapés (17 %). Au seuil de printemps (11,2) appliqué toute l'année, on aurait environ 81 jours d'alerte par an ([02_avant_ete_seuils.csv](calculs/resultats/02_avant_ete_seuils.csv)).

**H2 — Ajouter d'autres variables à l'IFM attrape plus de feux.**
- *Verdict : infirmée.* BUI, DC, humidité et week-end n'améliorent pas l'IFM seul (analyse du fil Power BI, non reprise dans le script). On garde l'IFM, et Météo des forêts l'été.

### Limites du diagnostic
- L'IFM Copernicus n'est pas le niveau Météo des forêts. Correspondance **estimée** sur 2024-2025 : IFM médian 25,5 au niveau 2 (de 13,6 à 40,9). On rejoue l'historique avec IFM ≥ 21,3 ≈ niveau 2.
- BDIFF : 5 années sans aucune ligne (2007, 2008, 2012, 2013, 2024), exclues et jamais comptées comme zéro feu.
- Coûts réels du SDIS inconnus : le coût d'une équipe est **estimé** à partir de l'indemnité horaire des volontaires.

## B. Objectifs SMART (un par question analytique)

| | Question | Objectif SMART | Départ (mesuré) | Cible | Délai |
|---|---|---|---|---|---|
| **O1** | Q07 À quelles périodes renforcer ? | Mettre en place la patrouille avant l'été et réduire la surface moyenne des feux hors saison partis un jour IFM ≥ 11,2, pour au plus 6 000 € par an. | **3,4 ha/feu** (81 ha / 24 feux, 15 saisons) | **2,5 ha/feu** (−25 %) | Patrouille prête au 1er mars 2027 ; lecture sur 2027-2031 |
| **O2** | Q06 Quel niveau déclenche le dispositif ? | Prépositionner 2 équipes les jours de niveau 2 Météo des forêts et réduire la surface moyenne des feux d'été dans la zone ces jours-là, pour au plus 17 000 € par an. | **11,0 ha/feu** (801 ha / 73 feux) | **8,2 ha/feu** (−25 %) | Règle en place au 4 juin 2027 ; lecture sur 2027-2029 |
| **O3** | Q01 Quelles zones renforcer ? | Garder une zone d'été qui regroupe au moins 75 % des hectares d'été avec au plus 40 % des communes. | **78 %** des hectares, 37 % des communes (test 2016-2025 : 81 %) | **≥ 75 %**, chaque saison | Vérifié à la fin de chaque saison 2027-2029 |
| **O4** | Q08 Le Loiret se comporte-t-il comme les autres ? | Calculer pour les 6 départements du Centre-Val de Loire la part des feux hors saison partis un jour IFM ≥ 11,2, pour savoir si la reco avant l'été vaut aussi chez les voisins et construire le groupe de comparaison. | Loiret **59 %** (24/41) ; autres : à mesurer. Contexte : feux hors saison 25 % Loiret, 34 % région, 43 % France | 6 départements sur 6 calculés | Avant le 1er mars 2027 |

### Pourquoi ces cibles et ces délais
- **−25 %** pour O1 et O2 : c'est le scénario central du ROI (25 % des hectares évités), pas un chiffre au hasard. Au-dessus du point mort (4,8 % avant l'été, 1,4 % l'été), la reco est rentable même si la cible n'est atteinte qu'en partie ([04_classement_roi.md](04_classement_roi.md)).
- **5 saisons pour O1** : seulement 1,6 feu par an tombe dans le périmètre (24 en 15 saisons). Sur 3 saisons on n'aurait que 5 feux, trop peu pour lire quoi que ce soit.
- **3 saisons pour O2** : environ 5 feux par an dans le périmètre (73 en 15 saisons), soit une quinzaine en 3 saisons.
- **75 % pour O3** : un peu sous la valeur mesurée (78 %) pour tolérer une saison moyenne, mais au-dessus de la période de choix 2006-2015 (48 %), qui était trop faible.
- **1er mars 2027 pour O1 et O4** : la patrouille doit être prête avant le printemps, où partent la plupart des feux hors saison.

### Test de cohérence de chaque objectif
- *O1 et O2* : on n'atteint pas la cible en trichant sur le seuil. Si on baisse le seuil, les jours et le coût montent, et le plafond de coût l'interdit.
- *O3* : on atteindrait 100 % en prenant toutes les communes. Le plafond de 40 % des communes l'interdit.
- *O4* : objectif de mesure, qui conditionne l'attribution ([03_attribution.md](03_attribution.md)).
