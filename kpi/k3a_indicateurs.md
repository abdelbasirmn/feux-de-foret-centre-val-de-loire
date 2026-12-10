# K3a - Indicateurs de la période avant l'été

**Ticket associé :** #11
**Date :** 10/12/2026
**Périmètre :** hors saison Météo des forêts (patrouille de printemps)
**Sources :** `gold_ifm_jour_loiret.csv`, `gold_feux_diagnostic_enrichi.csv`, `gold_communes_vulnerabilite.csv`, échanges du 10/12/2026

Ce document recense les indicateurs mobilisables pour la recommandation *« avant l'été »* : une patrouille déclenchée hors saison Météo des forêts, quand l'IFM atteint *11,2*.

## 1. Le problème posé

Météo des forêts n'est pas publiée avant l'été. Le SDIS n'a donc aucun indice sur cette période, alors que *41* feux y ont lieu sur les *163* de l'historique. La question n'est pas d'améliorer un indice — il n'y en a pas — mais d'en choisir un de substitution.

## 2. Indicateurs de déclenchement

| Indicateur | Calcul | Valeur mesurée | Source |
|---|---|---|---|
| *Jours d'alerte par an* | Jours où IFM ≥ *11,2* | *80,9* jours par an à l'année, dont *19,5* sur la période avant l'été | `gold_seuils_ifm.csv` |
| *Part des feux avant l'été couverts* | Feux hors saison sous IFM ≥ *11,2* / *41* × *100* | *83 %* des feux hors saison ont lieu sous *21,3*, donc sous *11,2* ils sont couverts | échanges, 14h25 |
| *Part des feux hors saison* | Feux de mars-mai et septembre-octobre / *163* × *100* | À confirmer sur `gold_feux_diagnostic_enrichi.csv` | — |
| *Coût de la patrouille* | *19,5* jours × coût journalier | *5 860 €/an* (hypothèse) | échanges, sommaire |
| *Journées d'équipe* | *19,5* jours | *19,5* journées par an |  |

Le seuil *11,2* n'est pas choisi pour sa couverture maximale (*94,5 %* des feux au seuil *5,2*) mais comme point d'équilibre : *80,9* jours par an reste tenable pour des patrouilles ponctuelles, là où *137* jours ne le sont pas.

## 3. Indicateurs d'impact

| Indicateur | Calcul | Valeur mesurée | Source |
|---|---|---|---|
| *Hectares couverts* | Hectares des feux hors saison sous le seuil | *5,4 ha/an* |  |
| *Gain prudent* | *5,4* × *10 %* × *5 000 €* | *2 700 €/an* — sous le coût |  |
| *Gain central* | *5,4* × *25 %* × *22 700 €* | ≈ *30 600 €/an* (*5 €* pour *1 €*) |  |
| *Point mort* | Part d'hectares à éviter pour rentrer dans ses frais | *4,8 %* |  |
| *Part du budget du SDIS* | *5 860 €* / *55 M€* × *100* | *0,01 %* | échanges, sommaire |

Deux lectures à ne pas séparer : le cas prudent n'est **pas rentable seul** (*2 700 €* pour *5 860 €* dépensés), le cas central l'est largement. Le point mort de *4,8 %* est plus exigeant que celui de l'été (*1,4 %*), parce qu'il y a peu d'hectares à sauver hors saison.

## 4. Indicateurs de suivi de la patrouille

| Indicateur | Calcul | Valeur de référence | Source |
|---|---|---|---|
| *Efficacité de la patrouille* | Hectares évités / hectares couverts × *100* | *10 %*, *25 %* ou *50 %* — hypothèse critique | échanges, 14h15 |
| *Part des feux de cause inconnue* | Feux sans cause identifiée / total × *100* | *84 %* aujourd'hui |  |
| *Nombre de feux observés tôt* | Feux détectés par la patrouille avant extension | À mesurer en saison | — |
| *Disponibilité des volontaires au printemps* | Effectif disponible / effectif total | À obtenir du SDIS | — |

L'argument de la cause inconnue est le plus solide de cette recommandation : une patrouille de printemps fait baisser la part des feux dont on ne connaît pas l'origine, ce qui améliore toutes les analyses des saisons suivantes. C'est un bénéfice qui ne se compte pas en euros, et il est mesurable.

## 5. KPI proposés pour le dashboard

| Code | KPI | Rôle | Question |
|---|---|---|---|
| KPI-A1 | *Jours de patrouille hors saison* | Volume de contrôle | Q07 |
| KPI-A2 | *Feux hors saison non anticipés* | KPI principal | Q04, Q05 |
| KPI-A3 | *Part des feux de cause inconnue* | KPI secondaire | Q05 |
| KPI-A4 | *Hectares couverts hors saison* | Garde-fou | Q01 |

Les fiches CAPER de ces quatre KPI suivent la même structure que celles du K3 : caractéristique, formulation, plan de mesure, évaluation, référence, limite.

### KPI-A1 — *Jours de patrouille hors saison*

**C :** donne la charge réelle que la patrouille impose aux centres, indépendamment des feux qu'elle détecte.

**A :** Nombre de jours par an où l'IFM atteint *11,2* sur la période hors saison Météo des forêts.

**P :** `gold_ifm_jour_loiret.csv`, colonnes *date* et *ifm_moyen*. Valeur : *19,5* jours par an. Fréquence annuelle.

**E :** cible de maintien autour de *19,5* jours. Toute hausse du nombre de jours doit être répercutée sur le coût, qui est une hypothèse à *5 860 €/an*.

**R :** *19,5* jours.

**Limite :** le nombre de jours dépend du seuil *11,2*, qui a été calibré à l'échelle du département ; un seuil local donnerait un compte différent.

### KPI-A2 — *Feux hors saison non anticipés*

**C :** mesure ce que la patrouille rattrape des *41* feux hors saison, et alimente directement la question des feux partis par indice bas.

**A :** Feux survenus hors saison sous le seuil de déclenchement, rapportés au total hors saison.

**P :** `gold_feux_diagnostic_enrichi.csv` (dates et IFM par feu) croisé avec les dates de `gold_ifm_jour_loiret.csv`. Fréquence annuelle.

**E :** à mesurer en premier lieu : la valeur de référence est celle de l'historique, la cible sera de la réduire.

**R :** à calculer.

**Limite :** l'IFM est une moyenne départementale ; un feu hors saison un jour d'IFM bas n'est pas nécessairement détectable autrement.

### KPI-A3 — *Part des feux de cause inconnue*

**C :** c'est le bénéfice le plus durable de la recommandation avant l'été : plus de feux observés tôt, mieux connus, et des analyses suivantes plus fiables.

**A :** Feux sans cause identifiée ÷ feux totaux × *100*.

**P :** colonne *attribution_cause* (renseignée dans le dashboard, vide dans les CSV). Valeur de référence : *84 %* de causes inconnues.

**E :** cible de baisse à chaque saison. Un gain de *10* points rendrait exploitables des analyses aujourd'hui impossibles.

**R :** *84 %*.

**Limite :** la mesure dépend de la qualité du renseignement par les équipes et non seulement du nombre de patrouilles.

### KPI-A4 — *Hectares couverts hors saison*

**C :** garde-fou : il empêche de présenter la patrouille comme rentable si elle ne couvre presque rien.

**A :** Hectares des feux hors saison sous le seuil, par an.

**P :** `gold_feux_diagnostic_enrichi.csv`, colonne *surface_ha_num*. Valeur : *5,4 ha/an*.

**E :** le point mort est de *4,8 %* d'hectares évités, contre *1,4 %* pour l'été. C'est la cible la plus exigeante du plan.

**R :** *5,4 ha/an*.

**Limite :** faible volume, donc forte sensibilité : un ou deux feux hors saison font varier l'indicateur d'un tiers.

## 6. Limites générales

- **Les coûts sont des hypothèses**, explicitement marquées comme telles dans le fil : *300 €* par jour et par équipe.
- **L'efficacité de la patrouille (*10*, *25*, *50 %*) est l'hypothèse la plus fragile** de tout le plan, et elle ne se déduit d'aucune donnée.
- Les gains sont des **dépenses évitées**, pas des recettes : ils ne rentrent pas dans la caisse du SDIS.
- Le cas prudent est **non rentable seul** : la recommandation avant l'été ne se défend pas sur ce scénario.
