# K3b - Indicateurs de la période été

**Ticket associé :** #10
**Date :** 10/12/2026
**Périmètre :** saison Météo des forêts, niveau ≥ 2 (prépositionnement d'été)
**Sources :** `gold_ifm_jour_loiret.csv`, `gold_feux_diagnostic_enrichi.csv`, `gold_communes_vulnerabilite.csv`, `SDIS45_Dashboard_Data.xlsx`, échanges du 10/12/2026

Ce document recense les indicateurs mobilisables pour la recommandation *« été »* : *2* équipes prépositionnées dans les communes forestières les jours de niveau *2* de Météo des forêts.

## 1. Le problème posé

En été, l'indice fonctionne déjà : les jours où l'IFM atteint *21,3* ou plus (equivalent du niveau 2 de météo des forêts), on retrouve *94 %* des hectares brûlés et *19* des *20* grands feux. Le défaut n'est pas l'anticipation, c'est le ciblage — *83 %* de ces jours d'alerte ne connaissent aucun feu. La question n'est donc pas *quand* déclencher, mais *où* envoyer les équipes.

## 2. Indicateurs de déclenchement

| Indicateur | Calcul | Valeur mesurée | Source |
|---|---|---|---|
| *Jours d'alerte par an* | Jours de niveau ≥ *2* Météo des forêts | *28,2* jours par an (*29* en *2025*) | `gold_seuils_ifm.csv`,  |
| *Correspondance des deux indices* | IFM médian les jours de niveau *2* | *25,5* — proche du seuil *21,3* |  |
| *Jours au seuil *21,3* en *2025* | Comptage annuel | *34* jours, contre *29* au niveau *2* |  |
| *Feux couverts par les deux règles en 2025* | Feux attrapés / feux totaux | *9* feux sur *9* — les règles se recoupent |  |
| *Jours d'alerte sans feu* | Jours au-dessus du seuil sans feu / jours au-dessus × *100* | *83,5 %* au seuil *21,3* | `Seuils_IFM` (dashboard) |
| *Coût du prépositionnement* | *2* équipes × *300 €* × *28,2* jours | *16 920 €/an* (hypothèse) | échanges, sommaire |

Deux indices pour un seul déclenchement : Météo des forêts niveau *2* est la règle à **afficher** pour le SDIS, puisque c'est son indice officiel ; l'IFM *21,3* sert à **rejouer** les *15* saisons passées, parce que Météo des forêts n'existe que depuis *2024*. Combiner les deux n'apporte rien : les règles se recoupent.

## 3. Indicateurs de ciblage

| Indicateur | Calcul | Valeur mesurée | Source |
|---|---|---|---|
| *Communes retenues* | Communes ayant au moins *500 ha* de forêt (BD Forêt) | *121* communes |  |
| *Part de l'effort* | Effectif mobilisé dans ces communes / total | *39 %* de l'effort | échanges, sommaire |
| *Part des hectares couverts* | Hectares brûlés dans ces communes / total × *100* | *78 %* des hectares | échanges, sommaire |
| *Validation de la règle* | Règle choisie sur *2006*–*2015*, testée sur *2016*–*2025* | Confirmée sur la période de test |  |
| *Comparaison des critères* | Surface de forêt vs feux passés vs résineux | La surface de forêt fait mieux que les deux autres |  |
| *Hectares hors zone* | Hectares hors des *121* communes / total × *100* | *22 %* — les feux non couverts |  |

Le choix du critère est le point le plus solide de la recommandation : il a été **choisi sur une période et testé sur une autre**, et *BD Forêt* se met à jour, ce qui fait vivre la liste. Un critère fondé sur les feux passés ne couvrirait jamais une commune boisée qui n'a pas encore brûlé.

## 4. Indicateurs d'impact et de ROI

| Indicateur | Calcul | Valeur mesurée | Source |
|---|---|---|---|
| *Hectares couverts par an* | Hectares des feux d'été dans la zone | *53 ha/an* | échanges 14h19 |
| *Gain prudent* | *53* × *10 %* × *5 000 €* | *26 500 €/an* (*1,6 €* pour *1 €*) | échanges, sommaire |
| *Gain central* | *53* × *25 %* × *22 700 €* | ≈ *300 800 €/an* (≈ *18 €* pour *1 €*) | échanges, sommaire |
| *Gain optimiste* | *53* × *50 %* × *22 700 €* | ≈ *601 500 €/an* | échanges, sommaire |
| *Point mort central* | Part d'hectares évités pour rentrer dans ses frais | *1,4 %* (*6,3 %* à *5 000 €/ha*) | échanges, sommaire |
| *Bilan sur 15 saisons* | Gain cumulé | ≈ *4,29 M€* | échanges 14h38 |
| *Part du budget du SDIS* | *16 920 €* / *55 M€* × *100* | *0,03 %* | échanges, sommaire |

## 5. Indicateurs de fragilité

Ce sont eux qui donnent sa valeur à la recommandation : ils disent où elle casse.

| Indicateur | Calcul | Valeur mesurée | Source |
|---|---|---|---|
| *Gain sans les 2 très grands feux* | Hectares couverts hors Manchecourt et Vienne-en-Val | *21 ha/an* au lieu de *53* | échanges 14h19 |
| *Cas prudent sans les 2 très grands feux* | Gain prudent recalculé | *10 500 €/an* — **sous le coût** | échanges 14h19 |
| *Cas central sans les 2 très grands feux* | Gain central recalculé | ≈ *119 000 €/an* — reste positif | échanges 14h19 |
| *Feux non couverts (hors zone)* | Feux hors des *121* communes, *2016*–*2025* | *29* feux sur *86* |  |
| *Hectares sous le seuil* | Hectares des feux les jours sous le seuil | ≈ *6 %* des hectares |  |
| *Disponibilité des volontaires* | Effectif disponible en juillet-août / total | À obtenir du SDIS | — |
| *Grands feux (= 10 ha ou plus)* | Feux de *10 ha* et plus / total × *100* | *24* feux, *15 %* des feux, *82 %* des hectares | échanges, sommaire |
| *Rapport à la forêt* | Grands feux pour *100 000 ha* de forêt | *11,4* (Loiret) contre *13,1* (France) | échanges, sommaire |

Le résultat le plus important pour la décision est que **le gain de l'été repose sur l'arrêt précoce de rares grands feux**. *24* feux portent *82 %* des hectares : la recommandation ne se juge pas sur le nombre de feux couverts, mais sur sa capacité à intercepter ces quelques-là.

## 6. Indicateurs écartés — et pourquoi

Ces variables ont été testées et **ne doivent pas être présentées comme des déclencheurs**.

| Variable | Test | Résultat |
|---|---|---|
| *BUI* | Quand l'IFM dépasse *18*, le BUI dépasse *40* dans *99 %* des cas | N'ajoute rien |
| *DC (Drought Code)* | Même logique que le BUI | Non retenu |
| *Humidité* | Alerte à humidité ≤ *35 %* : *34 %* d'alertes en moins | *14* jours avec feu perdus |
| *ETP* | Modèles à *7* indices | À nombre d'alertes égal, *71* à *74* jours avec feu contre *73* à l'IFM seul |
| *Week-end, vacances* | Croisement jour/feux | Corrélation non établie : *39* feux en semaine en juillet ne prouvent pas la cause humaine |
| *Résineux* | Comparaison des critères de ciblage | Fait moins bien que la surface de forêt |
| *IFM local (centroïde forestier)* | Comparaison classe locale / départementale | *141* feux sur *163* gardent la même classe |

Ce résultat négatif est en soi une conclusion utile : **inutile de compliquer le déclenchement**. Toute tentative d'ajouter un indice se paie en feux manqués.

## 7. KPI proposés pour le dashboard

| Code | KPI | Rôle | Question |
|---|---|---|---|
| KPI-B1 | *Feux non anticipés (IFM < 21,3)* | KPI principal | Q04 |
| KPI-B2 | *Part des feux échappés (≥ 1 ha)* | KPI secondaire | Q01, Q08 |
| KPI-B3 | *Jours de renfort sans feu* | Garde-fou | Q06 |
| KPI-B4 | *Départs de feu recensés* | Volume de contrôle | Toutes |
| KPI-B5 | *Part des hectares couverts par les 121 communes* | KPI de ciblage | Q01, Q02 |
| KPI-B6 | *Gain net par an* | ROI | Q10 |

Les KPI-B1 à KPI-B4 sont **ceux du dashboard** (feuille *KPI_GardeFous*) ; les fiches CAPER complètes figurent dans le K3. Les deux suivants sont nouveaux, propres à la recommandation été.

### KPI-B5 — *Part des hectares couverts par les 121 communes*

**C :** c'est l'indicateur qui justifie tout l'été. Il dit si le ciblage tient sa promesse — concentrer l'effort là où brûle l'essentiel des hectares — et il se vérifie chaque saison, puisque *BD Forêt* évolue.

**A :** Hectares brûlés dans les *121* communes forestières ÷ hectares brûlés totaux × *100*.

**P :** `gold_communes_vulnerabilite.csv` (colonne *ha_foret* pour reconstruire la liste au seuil de *500 ha*) croisé avec `gold_feux_diagnostic_enrichi.csv` (colonnes *code_insee* et *surface_ha_num*). Valeur : *78 %* des hectares. Fréquence annuelle.

**E :** cible de maintien à *78 %*. Une baisse sous *70 %* sur *2* saisons signifierait que la forêt du département a changé de répartition, et que la liste doit être recalculée.

**R :** *78 %* des hectares pour *39 %* de l'effort.

**Limite :** la liste se reconstruit sur `gold_communes_vulnerabilite.csv`, qui porte *325* communes ; les *121* du fil n'ont pas été recalculées ici faute du fichier complet de surfaces forestières. Le principe de la règle est validé, sa reproduction exacte reste à faire.

### KPI-B6 — *Gain net par an*

**C :** mesure l'effet économique de la recommandation, en face de son coût, et rend visible la fragilité du scénario prudent.

**A :** Gain net = (Hectares couverts × efficacité × valeur de l'hectare) − coût.

**P :** coût *16 920 €/an*, *53 ha* couverts. Trois scénarios : prudent *26 500 €*, central ≈ *300 800 €*, optimiste ≈ *601 500 €*. Fréquence annuelle.

**E :** cible de rester positif dans le scénario prudent. C'est la condition pour que la recommandation tienne devant le SDIS sans s'appuyer sur l'hypothèse favorable.

**R :** positif de *1,6 €* pour *1 €* au minimum.

**Limite :** **toutes les hypothèses du calcul sont fragiles** — *300 €* le jour et par équipe, *22 700 €/ha*, efficacité de *10* à *50 %*. Sans les deux plus grands feux, le scénario prudent devient négatif. Ce KPI doit être présenté avec ses trois scénarios, jamais seul.

## 8. Les deux recommandations ensemble (source : les statistiques des services d'incendies et de secours- édition 2023)

| Indicateur | Avant l'été | Été | Ensemble |
|---|---|---|---|
| Coût annuel | *5 860 €* | *16 920 €* | *22 780 €* |
| Journées d'équipe | *19,5* | *2* × *28,2* | ≈ *76* |
| Hectares couverts | *5,4 ha* | *53 ha* | *58,8 ha* |
| Feux anticipés | — | — | *97* sur *163* |
| Hectares couverts | — | — | *882* sur *1 229* (*72 %*) |
| Gain central | ≈ *30 600 €* | ≈ *300 800 €* | ≈ *333 700 €* |
| Part du budget (*55 M€*) | *0,01 %* | *0,03 %* | *0,04 %* |

Le plan annuel tient dans *0,04 %* du budget et *76* journées d'équipe sur *2 440* pompiers. S'il ne fallait garder qu'une recommandation, c'est l'été : il porte *88 %* des hectares.

## 9. Limites générales

- **Hypothèse à valider avec le SDIS** : le coût de *300 €* par jour et par équipe, la valeur de *22 700 €* par hectare, et l'efficacité de la patrouille.
- Les gains sont des **dépenses évitées**, jamais des recettes.

