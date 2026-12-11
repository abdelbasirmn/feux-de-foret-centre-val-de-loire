# Pipeline Bronze → Silver → Gold (BDIFF × Météo des forêts × IFM Copernicus)

Choix techniques (retour de l'intervenant, décision du 30/11) : Python/pandas pour
préparer, DuckDB comme entrepôt local, SQL pour les jointures, Power BI pour afficher.
Script : `scripts/pipeline_medaillon.py`.

## Pourquoi l'IFM Copernicus

Météo des forêts n'existe dans nos données que depuis juin 2024. Avec BDIFF, cela ne
laisse qu'une saison exploitable (2025, 9 feux) : trop peu pour choisir un seuil.
L'IFM (indice forêt météo, *Fire Weather Index*) Copernicus est calculé chaque jour
depuis 2006 (ticket #14). On le croise avec les 163 feux BDIFF du Loiret de 2006 à 2025.

## Les tables

| Couche | Tables | Rôle |
| --- | --- | --- |
| Bronze | `bronze_bdiff`, `bronze_mdf`, `bronze_copernicus` | Copie fidèle des sources, avec fichier source et date de chargement. Copernicus : 1 ligne = 1 indice × 1 jour × 1 point, lue depuis les GRIB du manifeste (statut OK, MD5 vérifié) |
| Silver | `silver_feux`, `silver_mdf`, `silver_ifm`, `ref_classes_ifm`, `silver_ifm_loiret_jour` | Typage, hectares, codes département sur 2 caractères, date de validité J1 = publication + 1 jour, 7 indices FWI en colonnes, IFM journalier du Loiret, contrôles (clé `(Année, Numéro)` unique, 92 points par jour, aucun jour manquant, 20 points dans l'emprise du Loiret) |
| Gold | `gold_feux_loiret`, `gold_risque_jour_loiret`, `gold_niveaux_departements`, `gold_ifm_jour_loiret`, `gold_synthese_classes_ifm`, `gold_seuils_ifm` | Tables pour Power BI, exportées dans `resultats/` (séparateur `;`, virgule décimale, UTF-8) |

Détail des tables Gold ajoutées :

- `gold_feux_loiret` : 1 ligne = 1 feu (163, 2006–2025), avec l'IFM moyen du Loiret le jour de l'alerte et sa classe.
- `gold_ifm_jour_loiret` : 1 ligne = 1 jour de 2006 à 2025 (7 305 jours) : IFM moyen et maximum, classe, feux du jour, niveau Météo des forêts quand il existe.
- `gold_synthese_classes_ifm` : par classe d'IFM, jours, jours avec feu, feux, part des jours avec feu.
- `gold_seuils_ifm` : pour chaque seuil testé, jours de renfort par an, part des feux couverts, part des jours de renfort sans feu.

## Règles de calcul (à savoir pour la soutenance)

- **IFM du Loiret** : moyenne des 20 points de la grille Copernicus situés dans le rectangle 47,35–48,20 N / 1,6–3,2 E (même emprise que les fichiers du Loiret de Thanael). On garde aussi le maximum des 20 points.
- **Date** : l'IFM d'un jour est valable à midi ce jour-là ; la clé de jointure avec BDIFF est la date de première alerte.
- **Classes** (échelle EFFIS) : Faible < 11,2 ; Modéré 11,2–21,3 ; Élevé 21,3–38 ; Très élevé 38–50 ; Extrême ≥ 50. Borne basse incluse.
- **Couverture BDIFF** : un jour sans feu compte comme zéro seulement si son année contient au moins un feu dans l'export. Les années 2007, 2008, 2012, 2013 et 2024 n'ont aucune ligne : elles sont exclues des taux, jamais comptées à zéro. Il reste 15 saisons.
- **Seuil simulé** : un jour est « renforcé » si l'IFM moyen du Loiret est supérieur ou égal au seuil.

Résultats de référence (relance du 08/12/2026) :

| Classe IFM | Jours | Jours avec feu | % jours avec feu | Feux | Part des feux |
| --- | ---: | ---: | ---: | ---: | ---: |
| Faible | 4 263 | 23 | 0,5 % | 23 | 14,1 % |
| Modéré | 734 | 35 | 4,8 % | 42 | 25,8 % |
| Élevé | 427 | 60 | 14,1 % | 68 | 41,7 % |
| Très élevé | 49 | 17 | 34,7 % | 22 | 13,5 % |
| Extrême | 4 | 2 | 50,0 % | 8 | 4,9 % |

| Seuil IFM | Jours de renfort par an | Feux couverts | Jours de renfort sans feu |
| ---: | ---: | ---: | ---: |
| 11,2 | 80,9 | 140 / 163 (85,9 %) | 90,6 % |
| 21,3 | 32,0 | 98 / 163 (60,1 %) | 83,5 % |
| 38,0 | 3,5 | 30 / 163 (18,4 %) | 64,2 % |

Les 135 feux de 2015 à 2025 sont identiques, colonne par colonne, à l'ancienne
version de `gold_feux_loiret.csv` (export `Incendies.csv`).

Limites : l'IFM est un indice météo, pas un niveau de vigilance officiel ; le
rectangle déborde un peu du Loiret ; le Loiret ne compte que 163 feux en 15 saisons.

## Relance depuis un clone propre

Les données brutes ne sont pas versionnées (`data/` est dans `.gitignore`).

```
pip install -r requirements.txt
python scripts/relancer_pipeline.py --brutes "C:/chemin/vers/brutes" --grib-depuis "C:/chemin/vers/le/depot/qui/a/les/GRIB"
```

`relancer_pipeline.py` copie les fichiers bruts dans `data/brutes` (dont
`bdiff/incendies_45_2006-2025.csv`, extrait de l'export BDIFF du 28/11/2026), copie
les GRIB listés dans `docs/sources/manifeste_copernicus.csv` si `--grib-depuis` est
donné, lance `pipeline_loiret_2025.py` (ticket #33, avec la couverture documentée dans
`LISEZMOI-ticket-33.md`) puis `pipeline_medaillon.py`, et écrit
`journal_relance.txt` en UTF-8 : SHA testé, versions, commandes, sorties et
empreintes des CSV produits.
