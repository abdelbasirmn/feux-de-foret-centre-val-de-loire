# Cadrage technique - Feux de forêt dans le Loiret

## Projet et dépôt

Le projet étudie les feux de forêt en Centre-Val de Loire, avec un focus sur le Loiret (45).

[Dépôt GitHub du projet](https://github.com/abdelbasirmn/feux-de-foret-centre-val-de-loire)

## Sources et périmètre

BDIFF `Incendies.csv` contient une ligne par feu enregistré. L’export utilisé cible le Loiret (45), les feux de type F et les alertes de 2015 à 2025. Les champs utilisés sont `Année`, `Numéro`, le département, la date de première alerte et la surface parcourue en m², convertie en hectares. La clé de contrôle est `(Année, Numéro)`. La couverture BDIFF retenue pour 2025 reste à confirmer dans la PR #28. [Export et couverture](https://github.com/abdelbasirmn/feux-de-foret-centre-val-de-loire/blob/68ec7c4fb8356cab5492967f7bfe6956f3ce6be4/docs/pipeline/LISEZMOI-ticket-33.md)

Météo des forêts `mdf_2025..csv` contient une ligne par bulletin et par département. Le traitement utilise le département, l’horodatage de publication et les niveaux J1 et J2. Il convertit l’heure en heure de Paris, calcule la date de validité J1 et la rapproche de la date de première alerte BDIFF. La table Loiret couvre 120 dates J1, du 4 juin au 1er octobre 2025. Les jours hors couverture BDIFF confirmée sont distingués des jours sans feu enregistré. [Script](https://github.com/abdelbasirmn/feux-de-foret-centre-val-de-loire/blob/68ec7c4fb8356cab5492967f7bfe6956f3ce6be4/scripts/pipeline_loiret_2025.py) · [CSV](https://github.com/abdelbasirmn/feux-de-foret-centre-val-de-loire/blob/68ec7c4fb8356cab5492967f7bfe6956f3ce6be4/resultats/mart_risque_departement_jour_45_2025.csv)

ADMIN EXPRESS, BD Forêt V2, DFCI, OCS GE et les données climatologiques restent des sources d’appui. Sentinel‑2, BD ALTI et BD TOPO sont hors du périmètre exploité. Le rapprochement historique BDIFF × IFM Copernicus reste à valider avant toute recommandation de seuil.

## Stack et relance

Sur `main`, le pipeline Loiret utilise Python et pandas, produit une table CSV et s’appuie sur Power BI Desktop pour la restitution. La variante Bronze/Silver/Gold avec DuckDB a été testée sur `feature/pipeline-medaillon` au SHA `05a58544299ec14ed65d116c6a5c7023027a8d87`. La relance nécessite les exports bruts. [Procédure sur `main`](https://github.com/abdelbasirmn/feux-de-foret-centre-val-de-loire/blob/68ec7c4fb8356cab5492967f7bfe6956f3ce6be4/docs/pipeline/LISEZMOI-ticket-33.md) · [Relance de la variante DuckDB](https://github.com/abdelbasirmn/feux-de-foret-centre-val-de-loire/issues/20#issuecomment-7427683503)
