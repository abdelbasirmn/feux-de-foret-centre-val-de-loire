# 02 — Fiches indicateurs (9 rubriques + RACER), jeu d'indicateurs, référence, bruit et seuils d'alerte

> Objectifs : [01_diagnostic_objectifs.md](01_diagnostic_objectifs.md). Calcul : [calculs/calculer_kpi.py](calculs/calculer_kpi.py). Définitions, unités et lignée : [05_decisions_catalogue.md](05_decisions_catalogue.md).
> Règle du cours appliquée à chaque fiche : **un indicateur n'est gardé que si sa valeur change une action**. La rubrique 8 dit laquelle.

**Sources communes**
- **BDIFF** Loiret, feux de forêt 2006-2025 : 163 feux sur 15 saisons couvertes ([calculs/entrees/gold_feux_loiret.csv](calculs/entrees/gold_feux_loiret.csv)). Date, surface et code INSEE renseignés pour 100 % des feux.
- **IFM Copernicus** (CEMS Fire historical, `fwinx`), moyenne des points de grille du Loiret par jour ([calculs/entrees/gold_ifm_jour_loiret.csv](calculs/entrees/gold_ifm_jour_loiret.csv)). Aucune valeur manquante.
- **BD Forêt V2** (IGN), surface de forêt par commune, 325 communes (table de Thanael, [calculs/entrees/foret_communes_45.csv](calculs/entrees/foret_communes_45.csv)).
- Années sans aucune ligne BDIFF (2007, 2008, 2012, 2013, 2024) : exclues (décision D2).

## Jeu d'indicateurs

| Code | Indicateur | Rôle | Objectif | Valeur de départ |
|---|---|---|---|---|
| **K1** | Surface par feu hors saison, jours IFM ≥ 11,2 | **KPI principal (résultat)** | O1 | 3,4 ha/feu |
| K2 | Part des feux hors saison partis un jour de patrouille | KPI de moyen (le plan est-il au bon moment ?) | O1 | 59 % |
| **K3** | Surface par feu d'été dans la zone, jours de niveau 2 | **KPI principal (résultat)** | O2 | 11,0 ha/feu |
| K4 | Part des hectares d'été dans la zone des 121 communes | **KPI principal** | O3 | 78 % |
| K5 | Jours d'équipe par an et coût | Garde-fou de K1 à K4 (coût) | O1, O2 | 19,5 j (5 860 €) et 28,2 j × 2 (16 920 €) |
| K6 | Part des jours d'alerte sans feu | Garde-fou (alertes « pour rien ») | O1, O2 | 93 % avant l'été, 83 % l'été |
| K7 | Part des feux hors saison sur jours IFM ≥ 11,2, par département | Comparaison | O4 | Loiret 59 %, autres à mesurer |

**Écartés** (test : si la valeur double, qui agit autrement ?)
- *Nombre de feux par an* : de 8 à 26 selon l'année, il dépend de la météo et pas du dispositif. Gardé en contexte seulement.
- *Surface totale brûlée* : tirée par 2 feux (Manchecourt 2019, 250 ha ; Vienne-en-Val 2020, 240 ha). Remplacée par la surface **par feu** dans le périmètre de chaque reco.
- *Part des feux d'origine humaine* : cause renseignée pour 16 % des feux seulement.
- *Taux de feux sous le seuil, toute l'année* (I1 du brouillon) : il mélangeait printemps et été, alors que les deux saisons demandent deux seuils différents (H1). Remplacé par K2 et K3.

---

## K1 — Surface par feu hors saison, les jours IFM ≥ 11,2 · KPI principal de O1

| Rubrique | Contenu |
|---|---|
| 1. Question et objectif | Q07 « à quelles périodes renforcer ? » · O1 : faire passer la surface moyenne de 3,4 à 2,5 ha/feu. |
| 2. Formule | **Numérateur** : somme des surfaces des feux partis hors saison (avant le 4 juin ou après le 1er octobre) un jour où l'IFM moyen du Loiret est ≥ 11,2. **Dénominateur** : nombre de ces feux. **Unité** : ha par feu. |
| 3. Paramètres | Seuil 11,2 (borne EFFIS « modéré », fixée avant les calculs). Dates de saison 4 juin - 1er octobre (calendrier Météo des forêts). Si on monte le seuil à 15, on n'a plus que 12 feux dans le périmètre et l'indicateur n'est plus lisible ([02_avant_ete_seuils.csv](calculs/resultats/02_avant_ete_seuils.csv)). |
| 4. Grain et fréquence | Un feu. Calcul à la fin de chaque saison, lecture sur 5 saisons glissantes. Périmètre : Loiret. |
| 5. Source et champs | BDIFF `Date de première alerte`, `Surface parcourue (m2)` ; Copernicus `fwinx`. |
| 6. Lignes utilisables | 24 feux sur 15 saisons (100 % des feux ont une date, une surface et un IFM). |
| 7. Proxy et biais | On ne sait pas si un feu a été « limité » par la patrouille. **Proxy** : sa surface finale. Biais : un seul grand feu fait bouger la moyenne (2021 : 15 ha pour 2 feux). Sens : un printemps sec **gonfle** la surface sans lien avec la patrouille. L'IFM est une prévision : on utilise la valeur du jour, pas celle annoncée la veille (biais faible). |
| 8. Décision éclairée | Surface par feu en baisse → garder la patrouille. Stable après 5 saisons → revoir le placement (plus près de la forêt d'Orléans) ou arrêter. |
| 9. Propriétaire | Calcul : Ange. Relecture : Thanael. |

**SMART** : départ 3,4 ha/feu (mesuré) → cible 2,5 ha/feu ; délai 2027-2031 ; plafond de coût 6 000 €/an.

**RACER**
- *Relevant* : mesure directement ce que la patrouille doit réduire, la surface brûlée.
- *Accepted* : parlant pour un chef de centre (des hectares).
- *Credible* : le seuil et les dates sont écrits avant le calcul.
- *Easy* : un script, sources publiques.
- *Robust* : **faible**, 1,6 feu par an. D'où la lecture sur 5 saisons et le KPI de moyen K2.

**Détournement** : ne déclarer que les petits feux, ou cesser de saisir la surface. **Garde-fou** : K2 (nombre de feux attrapés) et contrôle par échantillon de BDIFF avec le SDIS. **Risque résiduel** : un feu évité n'apparaît nulle part.

**Référence, bruit, seuil d'alerte**
- Référence : 3,4 ha/feu sur 15 saisons ([08_kpi_par_saison.csv](calculs/resultats/08_kpi_par_saison.csv)).
- Bruit : sur 3 saisons glissantes, de 2,0 à 7,5 ha/feu. L'écart visé (−0,9 ha) est **plus petit que le bruit**. On ne conclura donc pas sur K1 seul : voir l'attribution.
- Seuil d'alerte : plus de 7,5 ha/feu sur 3 saisons → revoir le placement de la patrouille.

---

## K2 — Part des feux hors saison partis un jour de patrouille · KPI de moyen de O1

| Rubrique | Contenu |
|---|---|
| 1. Question et objectif | Q07 · O1 : la patrouille est-elle dehors les bons jours ? |
| 2. Formule | **Num.** : feux hors saison partis un jour IFM ≥ 11,2. **Dén.** : tous les feux hors saison. **Unité** : %. |
| 3. Paramètres | Seuil. 11,2 → 59 % ; 15 → 29 % ; 21,3 → 17 % ; 8 → 73 % mais 33,5 jours par an ([02](calculs/resultats/02_avant_ete_seuils.csv)). |
| 4. Grain et fréquence | Un feu · fin de saison · Loiret. |
| 5. Source et champs | Comme K1. |
| 6. Lignes utilisables | 41 feux hors saison, 100 %. |
| 7. Proxy et biais | « Jour de patrouille » n'existe pas encore : **proxy** = jour IFM ≥ 11,2. Biais : après 2027, on lira les vrais jours de patrouille, qui peuvent différer (équipe indisponible). |
| 8. Décision éclairée | Sous 50 % → baisser le seuil vers 8. Au-dessus de 70 % pour plus de 25 jours/an → le monter. |
| 9. Propriétaire | Ange. |

RACER : Relevant (bon moment) · Accepted · Credible · Easy · Robust (moyen : 2,7 feux hors saison par an).
**Détournement** : baisser le seuil pour gonfler K2. **Garde-fou** : K5 (jours et coût). **Référence** 59 % ; **bruit** : la part change d'une saison à l'autre selon 0 à 5 feux ; **seuil d'alerte** < 40 % sur 3 saisons.

---

## K3 — Surface par feu d'été dans la zone, les jours de niveau 2 · KPI principal de O2

| Rubrique | Contenu |
|---|---|
| 1. Question et objectif | Q06 « quel niveau déclenche le dispositif ? » · O2 : de 11,0 à 8,2 ha/feu. |
| 2. Formule | **Num.** : surface des feux d'été (4 juin - 1er octobre) partis dans une commune ≥ 500 ha de forêt un jour de niveau ≥ 2 Météo des forêts. **Dén.** : nombre de ces feux. **Unité** : ha par feu. |
| 3. Paramètres | Niveau 2 (sur l'historique : IFM ≥ 21,3). Seuil de forêt 500 ha. |
| 4. Grain et fréquence | Un feu · fin de saison · lecture sur 3 saisons. |
| 5. Source et champs | BDIFF, Météo des forêts `niveau_j1` (à partir de 2027), IFM pour l'historique, BD Forêt. |
| 6. Lignes utilisables | 73 feux sur 15 saisons, 100 %. Deux codes INSEE de communes fusionnées sont rattachés à leur commune nouvelle (décision D6). |
| 7. Proxy et biais | Historique : **IFM ≥ 21,3 remplace le niveau 2** (estimé : IFM médian 25,5 au niveau 2). Biais : les 2 plus grands feux pèsent 61 % des hectares. Sans eux, 20,7 ha/an couverts au lieu de 53,4 ([05_ete_variantes.csv](calculs/resultats/05_ete_variantes.csv)). |
| 8. Décision éclairée | En baisse → garder 2 équipes. Stable → tester un autre placement dans la zone, ou une 3e équipe les jours de niveau 3. |
| 9. Propriétaire | Thanael (zone et BD Forêt), Ange (calcul). |

**SMART** : départ 11,0 ha/feu (mesuré) → 8,2 ; 2027-2029 ; plafond 17 000 €/an.
RACER : Relevant · Accepted (niveau 2 = l'indice que le SDIS utilise déjà) · Credible · Easy · Robust **faible** (grands feux).
**Détournement** : ne compter que les feux hors zone. **Garde-fou** : K4. **Risque résiduel** : un grand feu hors zone ne pèse pas sur K3.
**Référence, bruit, seuil d'alerte** : 11,0 ha/feu ; sur 3 saisons glissantes, de 1,7 à 21,5 ha/feu ([08](calculs/resultats/08_kpi_par_saison.csv)). Bruit énorme, dû aux grands feux : la lecture passe par l'attribution. Seuil d'alerte : plus de 21,5 ha/feu sur 3 saisons.

---

## K4 — Part des hectares d'été dans la zone des 121 communes · KPI principal de O3

| Rubrique | Contenu |
|---|---|
| 1. Question et objectif | Q01 « quelles zones renforcer ? » · O3 : garder au moins 75 % avec au plus 40 % des communes. |
| 2. Formule | **Num.** : hectares des feux d'été dans les communes ≥ 500 ha de forêt. **Dén.** : tous les hectares d'été. **Unité** : %. |
| 3. Paramètres | Seuil de forêt (500 ha) → 121 communes, 37 % des communes, 86 % de la forêt ([06](calculs/resultats/06_ete_zone.csv)). |
| 4. Grain et fréquence | Un feu · fin de saison. |
| 5. Source et champs | BDIFF `Code INSEE`, `Surface` ; BD Forêt. |
| 6. Lignes utilisables | 122 feux d'été, 100 %. |
| 7. Proxy et biais | Le feu est localisé à la commune, pas au point. Biais : une grande commune boisée attire les feux de ses zones agricoles. |
| 8. Décision éclairée | Sous 75 % → revoir la liste des communes (seuil de forêt, ajout de communes touchées). |
| 9. Propriétaire | Thanael. |

RACER : Relevant · Accepted · Credible (règle choisie sur 2006-2015, testée sur 2016-2025 : 48 % puis 81 %) · Easy · Robust (moyen).
**Détournement** : élargir la zone. **Garde-fou** : part des communes (≤ 40 %). **Référence** 78 % ; seuil d'alerte < 75 %.

---

## K5 — Jours d'équipe par an et coût · garde-fou

Formule : jours où le seuil est atteint (avant l'été : IFM ≥ 11,2 hors saison ; été : IFM ≥ 21,3 en saison), moyenne par saison, × équipes × 300 €. Unité : jours/an et €/an. Valeurs : 19,5 j et 5 860 € avant l'été ; 28,2 j × 2 équipes et 16 920 € l'été ; total 22 780 €/an, soit 0,04 % d'un budget de 55 M€ ([07](calculs/resultats/07_plan_annuel.csv)). Décision : au-delà du plafond de O1 ou O2, monter le seuil. Biais : le carburant et l'usure du camion ne sont pas comptés (coût **sous-estimé**). Propriétaire : Abdelbasir.

## K6 — Part des jours d'alerte sans feu · garde-fou

Formule : jours d'alerte sans feu BDIFF / jours d'alerte. Valeurs : 93 % avant l'été, 83 % l'été. Ce n'est pas un échec : c'est le prix de la prévention. Un jour de patrouille reste 7 fois plus à risque qu'un jour ordinaire (6,8 % contre 1,0 %). Seuil d'alerte : si la part dépasse 95 % sur 3 saisons, monter le seuil. Risque résiduel : un jour sans feu peut être un feu évité.

## K7 — Part des feux hors saison sur jours IFM ≥ 11,2, par département · comparaison (O4)

Même formule que K2, par département du Centre-Val de Loire. Loiret : 59 %. Autres : **à mesurer** avec l'export BDIFF régional de Thanael. Contexte déjà connu (table Power BI `Comparaison_dep`) : feux hors saison = 25 % dans le Loiret, 34 % dans la région, 43 % en France. Décision : si la règle marche aussi chez les voisins, proposer la patrouille au niveau régional ; sinon, la garder propre au Loiret.

---

## Pre-mortem (dans 3 ans, le SDIS a pris une mauvaise décision à cause de ces KPI)

| Raison | Probabilité | Gravité | Garde-fou |
|---|---|---|---|
| Un grand feu fait monter K3 et on arrête une reco qui marchait | Forte | Forte | Lecture par l'attribution, pas sur K3 seul ; afficher K3 avec et sans les feux de plus de 100 ha. |
| Le niveau 2 Météo des forêts ne correspond pas à IFM 21,3 | Moyenne | Moyenne | Recalculer K3 sur les vrais niveaux dès BDIFF 2026. |
| Les petits feux ne sont pas saisis dans BDIFF | Moyenne | Moyenne | Contrôle par échantillon avec le SDIS. |
