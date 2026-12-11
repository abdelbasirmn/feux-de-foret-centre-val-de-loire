# 05 — Décisions et catalogue des indicateurs

> Les termes de données (BDIFF, IFM, Météo des forêts, BD Forêt, code INSEE…) sont définis dans le **glossaire du projet** ([docs/glossaire.md](../docs/glossaire.md), version complète en cours dans `docs/glossaire/glossaire.md`). Ils ne sont pas recopiés ici. Ce fichier ne garde que les décisions et les indicateurs propres au dossier KPI.

## A. Décisions

| N° | Décision | Raison | Alternative écartée | Ce que ça coûte |
|---|---|---|---|---|
| D1 | **Deux recommandations, pas une** : avant l'été (IFM ≥ 11,2) et l'été (niveau 2 Météo des forêts). | Un seul seuil rate le printemps (21,3 : 17 % des feux hors saison attrapés) ou alerte trop l'été (11,2 : 81 jours/an). | R1, R2, R3 du brouillon du 08/12 (un seuil unique + calendrier + zones séparés). | Deux règles à expliquer au SDIS. |
| D2 | Années **sans aucune ligne BDIFF** (2007, 2008, 2012, 2013, 2024) exclues, jamais comptées comme zéro feu. | On ne peut pas distinguer « 0 feu » de « non saisi ». Même règle que la pipeline. | Les compter à 0. | 5 saisons perdues, 15 restent. |
| D3 | **IFM ≥ 21,3 remplace le niveau 2** de Météo des forêts pour rejouer l'historique. | Météo des forêts n'existe que depuis 2024 ; IFM médian 25,5 au niveau 2 (2024-2025). | Ne travailler que sur 2025 (9 feux). | Correspondance estimée, à recalculer avec BDIFF 2026. |
| D4 | Seuils = **bornes EFFIS** (11,2 modéré, 21,3 élevé), fixées avant les calculs. | Bornes publiées, pas choisies après coup. | Chercher le « meilleur » seuil sur nos données. | Bornes européennes, pas calibrées pour le Loiret. |
| D5 | Zone d'été = **communes ≥ 500 ha de forêt** (BD Forêt), choisie sur 2006-2015, testée sur 2016-2025. | La forêt fait mieux que « là où il y a eu des feux », qui ne prédit pas les années suivantes. | Top 20 des communes brûlées (24,6 % des feux suivants seulement). | La règle ne regarde pas les essences (résineux). |
| D6 | Deux codes INSEE BDIFF de communes fusionnées (45192 → 45191, 45267 → 45051) sont rattachés à leur commune nouvelle pour la forêt. | Sinon des feux en forêt tombent « hors zone ». | Laisser le code BDIFF tel quel (55 % des hectares dans la zone au lieu de 78 %). | Table de passage à tenir à jour. |
| D7 | KPI principal = **surface par feu**, pas nombre de feux ni surface totale. | La reco vise à attaquer vite, donc à limiter la surface d'un départ. Le nombre de feux dépend de la météo. | Surface totale (tirée par 2 feux). | Indicateur très bruité, lu par l'attribution. |
| D8 | Coût d'une équipe = **300 €/jour** (indemnités seules). | Seul coût sourçable sans le SDIS. | Attendre les coûts du SDIS. | Coût sous-estimé (carburant, usure non comptés). |
| D9 | Valeur d'un hectare : **22 700 €** en central, **5 000 €** en prudent. | 340,5 M€ (Cour des comptes) ÷ 15 000 ha (Sénat) ; un prix bas pour tester. | Une seule valeur. | Valeur nationale, pas propre au Loiret. |
| D10 | **BUI, DC, humidité et week-end** ne sont pas ajoutés à l'IFM. | Ils n'attrapent pas plus de feux que l'IFM seul. | Un indice composite. | — |

## B. Catalogue des indicateurs

| Code | Nom | Définition | Unité | Grain | Lignée (source → calcul → résultat) | Statut |
|---|---|---|---|---|---|---|
| K1 | Surface par feu hors saison, jours IFM ≥ 11,2 | Surface des feux partis avant le 4 juin ou après le 1er octobre un jour IFM ≥ 11,2, divisée par leur nombre | ha/feu | feu | BDIFF + Copernicus → pipeline médaillon (`gold_feux_loiret`, `gold_ifm_jour_loiret`) → `calculer_kpi.py` → `08_kpi_par_saison.csv`, `09_groupes_comparaison.csv` | validé équipe |
| K2 | Part des feux hors saison partis un jour de patrouille | Feux hors saison un jour IFM ≥ 11,2 / feux hors saison | % | feu | idem → `02_avant_ete_seuils.csv` | validé équipe |
| K3 | Surface par feu d'été, zone, niveau 2 | Surface des feux d'été dans une commune ≥ 500 ha de forêt un jour de niveau ≥ 2 (historique : IFM ≥ 21,3), divisée par leur nombre | ha/feu | feu | BDIFF + Copernicus + BD Forêt (`foret_communes_45.csv`) → `calculer_kpi.py` → `08`, `09` | validé équipe |
| K4 | Part des hectares d'été dans la zone | Hectares d'été dans les 121 communes / hectares d'été | % | feu | BDIFF + BD Forêt → `05_ete_variantes.csv`, `06_ete_zone.csv` | validé équipe |
| K5 | Jours d'équipe et coût | Jours où le seuil est atteint, moyenne par saison, × équipes × 300 € | jours/an, €/an | jour | Copernicus → `02`, `03`, `05`, `07` | estimé (coût) |
| K6 | Part des jours d'alerte sans feu | Jours d'alerte sans feu BDIFF / jours d'alerte | % | jour | BDIFF + Copernicus → `02`, `05` | validé équipe |
| K7 | Part des feux hors saison sur jours IFM ≥ 11,2, par département | Comme K2, pour chaque département du Centre-Val de Loire | % | feu × département | BDIFF régional (export de Thanael) → à ajouter au script | à mesurer |

## C. Termes propres au dossier KPI

- **Hors saison** : avant le 4 juin ou après le 1er octobre, quand Météo des forêts ne publie pas de niveau.
- **Jour de patrouille / jour d'alerte** : jour où l'IFM moyen du Loiret atteint le seuil (11,2 hors saison, 21,3 l'été). Après 2027, ce sera le jour où l'équipe est réellement sortie.
- **Feu couvert** : feu parti un jour d'alerte (et, l'été, dans la zone). On ne dit pas qu'il a été évité.
- **Zone d'été** : les 121 communes du Loiret avec au moins 500 ha de forêt (BD Forêt).
- **Grand feu** : feu de 10 ha ou plus (24 feux, 82 % des hectares).
- **Point mort** : part des hectares couverts qu'il faut éviter pour que le bénéfice égale le coût.
- **Témoin** : groupe de feux sans la reco (autres jours, autres communes ou autres départements), choisi avant les résultats.
- **Bruit** : écart habituel de l'indicateur d'une fenêtre de 3 saisons à l'autre, sur 2006-2025.
- **Seuil d'alerte** : valeur au-delà du bruit observé qui déclenche une décision écrite. Ce n'est pas la cible.
