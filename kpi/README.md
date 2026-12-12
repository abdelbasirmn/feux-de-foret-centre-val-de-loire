# Dossier KPI — SDIS du Loiret, saison 2027

**La recommandation en une phrase** : un plan annuel en deux réglages.
1. **Avant l'été** (avant le 4 juin et après le 1er octobre, sans Météo des forêts) : 1 camion feux de forêt avec 4 volontaires patrouille les jours où l'IFM prévu atteint **11,2**, surtout autour de la forêt d'Orléans. 19,5 jours par an, **5 860 €/an**.
2. **L'été** : les jours de **niveau 2 Météo des forêts**, 2 équipes prépositionnées dans les **121 communes ≥ 500 ha de forêt**. 28,2 jours par an, **16 920 €/an**.

Ensemble : **22 780 €/an** (0,04 % du budget), 97 feux sur 163 et 882 ha sur 1 229 partis un jour où une équipe aurait été là (15 saisons 2006-2025).

## Contenu

| Fichier | Partie de la consigne |
|---|---|
| [01_diagnostic_objectifs.md](01_diagnostic_objectifs.md) | Diagnostic en 4 niveaux, hypothèses, 4 objectifs SMART (un par question, départ mesuré, cible et délai justifiés) |
| [02_fiches_indicateurs.md](02_fiches_indicateurs.md) | Jeu d'indicateurs, fiches en 9 rubriques + RACER, référence, bruit, seuils d'alerte, pre-mortem |
| [03_attribution.md](03_attribution.md) | Plan d'attribution des deux recos (témoins, règle de lecture fixée à l'avance) |
| [04_classement_roi.md](04_classement_roi.md) | Classement des objectifs, dossier ROI (coûts, bénéfices, statut, horizon, 3 scénarios, hypothèse critique, risques) |
| [05_decisions_catalogue.md](05_decisions_catalogue.md) | Décisions, catalogue des indicateurs (définition, unité, lignée). Glossaire : [06_glossaire.md](06_glossaire.md) |
| [06_glossaire.md](06_glossaire.md) | Glossaire : sources de données, vocabulaire de la méthode KPI, termes des deux recommandations |
| [calculs/](calculs/) | Le script, ses entrées et ses résultats |

## Relancer le calcul

Depuis la racine du dépôt (seule dépendance : pandas, déjà dans `requirements.txt`) :

```
python kpi/calculs/calculer_kpi.py
```

Le script affiche « 163 feux, 1229.2 ha, 15 saisons couvertes » et réécrit les 10 fichiers de `kpi/calculs/resultats/`.

## Entrées

Copiées dans `kpi/calculs/entrees/` pour que le dossier tourne seul, depuis main :

| Fichier | Origine | MD5 |
|---|---|---|
| `gold_ifm_jour_loiret.csv` | `resultats/` de la pipeline médaillon (commit 6102fa9, IFM Copernicus 2006-2025 × BDIFF) | b6a266bda6ddb627ad74af5353dc9f36 |
| `gold_feux_loiret.csv` | `resultats/` de la pipeline médaillon (commit 6102fa9, 163 feux) | 1be6c9a1013a85d52900bda15f1accf3 |
| `foret_communes_45.csv` | BD Forêt V2 (IGN), surface de forêt par commune, table de Thanael (`gold_communes_vulnerabilite.csv`) | c869ed2da10c157ff3f17a90dce86966 |

## Statut des chiffres

- **Mesuré** : tout ce qui sort du script (feux, hectares, jours, parts).
- **Sourcé** : indemnité horaire des volontaires (9,35 €/h), budget du SDIS (55 M€), surveillance actuelle (PDPFCI Loiret 2026-2035), coûts de lutte (Cour des comptes) et surfaces brûlées (Sénat).
- **Estimé** : coût d'une équipe (300 €/jour), valeur d'un hectare (22 700 €), correspondance niveau 2 ≈ IFM 21,3.
- **Hypothèse** : part des hectares évitée (10 %, 25 %, 50 %), valeur basse de l'hectare (5 000 €), coût initial.
