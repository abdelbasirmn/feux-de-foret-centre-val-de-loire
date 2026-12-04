# Pipeline Bronze → Silver → Gold (BDIFF × Météo des forêts)

Choix techniques (retour de l'intervenant, décision du 30/11) : Python/pandas pour
préparer, DuckDB comme entrepôt local, SQL pour les jointures, Power BI pour afficher.
Script : `scripts/pipeline_medaillon.py`.

| Couche | Tables | Rôle |
| --- | --- | --- |
| Bronze | `bronze_bdiff`, `bronze_mdf` | Copie fidèle des fichiers, tout en texte, avec fichier source et date de chargement |
| Silver | `silver_feux`, `silver_mdf` | Typage, hectares, codes département sur 2 caractères, date de validité J1 = publication + 1 jour, formats 2024–2026 harmonisés, contrôles (clé `(Année, Numéro)` unique, un bulletin par département et par jour, niveaux 1 à 4) |
| Gold | `gold_feux_loiret`, `gold_risque_jour_loiret`, `gold_niveaux_departements` | Tables pour Power BI, exportées dans `resultats/` (séparateur `;`, virgule décimale, UTF-8) |

Couverture BDIFF : un jour sans feu compte comme zéro seulement si son année
contient au moins un feu dans l'export. Sinon (2024, 2026), `nb_feux` reste vide.

## Relance depuis un clone propre

Les données brutes ne sont pas versionnées (`data/` est dans `.gitignore`).

```
pip install -r requirements.txt
python scripts/relancer_pipeline.py --brutes "C:/chemin/vers/brutes"
```

`relancer_pipeline.py` copie les fichiers bruts dans `data/brutes`, lance
`pipeline_loiret_2025.py` (ticket #33, avec la couverture documentée dans
`LISEZMOI-ticket-33.md`) puis `pipeline_medaillon.py`, et écrit
`journal_relance.txt` en UTF-8 : SHA testé, versions, commandes, sorties et MD5
des CSV produits.
