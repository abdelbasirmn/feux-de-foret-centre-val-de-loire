"""
Pipeline Bronze -> Silver -> Gold (BDIFF + Meteo des forets), entrepot DuckDB.

Pourquoi trois couches :
  - Bronze : copie fidele des fichiers sources, tout en texte, sans rien corriger.
             On ajoute seulement le nom du fichier et la date de chargement (tracabilite).
  - Silver : donnees propres et typees (dates, nombres, codes departement harmonises),
             avec controles qualite (cle unique, doublons, valeurs autorisees).
  - Gold   : tables metier pretes pour Power BI, construites en SQL (jointures).

Choix techniques (retour de la prof + decision du 30/11) : pandas pour preparer,
DuckDB comme entrepot, SQL pour les jointures, Power BI pour afficher.

Entrees (dans le dossier des donnees brutes, par defaut data/brutes du depot) :
  - bdiff/Incendies.csv                 export BDIFF Loiret, 1 ligne = 1 feu
  - météo-des-forêts/mdf_AAAA..csv      1 ligne = 1 bulletin x 1 departement

Sorties :
  - data/entrepot.duckdb                l'entrepot (toutes les tables des 3 couches)
  - resultats/gold_*.csv                les tables Gold pour Power BI
                                        (separateur ;, virgule decimale, UTF-8)

Relance, depuis la racine du depot :  python scripts/pipeline_medaillon.py
Autre dossier brut :                  python scripts/pipeline_medaillon.py --brutes "C:/.../brutes"
Dependances : pandas, duckdb.
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

import duckdb
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
CHEMIN_ENTREPOT = RACINE / "data" / "entrepot.duckdb"
DOSSIER_RESULTATS = RACINE / "resultats"
DEPARTEMENT = "45"


# =============================================================================
# BRONZE : copie fidele, tout en texte
# =============================================================================
def lire_bronze_bdiff(chemin):
    """L'export BDIFF commence par des lignes de resume avant l'en-tete."""
    with open(chemin, encoding="utf-8") as f:
        debut = [f.readline() for _ in range(10)]
    ligne_entete = next(i for i, l in enumerate(debut) if "Code INSEE" in l)

    df = pd.read_csv(chemin, sep=";", skiprows=ligne_entete, dtype=str,
                     encoding="utf-8", keep_default_na=False)
    # On garde aussi les criteres de l'export (periode, departement, type de feu).
    df["_criteres_export"] = " | ".join(l.strip() for l in debut[:ligne_entete])
    df["_fichier_source"] = chemin.name
    return df


def lire_bronze_mdf(fichiers):
    """Les fichiers 2024/2025 sont separes par des virgules, 2026 par des points-virgules,
    et la colonne du nom s'appelle dep_nom ou nom_dep : on lit tel quel, on harmonise en Silver."""
    morceaux = []
    for chemin in fichiers:
        df = pd.read_csv(chemin, sep=None, engine="python", dtype=str, keep_default_na=False)
        df["_fichier_source"] = chemin.name
        morceaux.append(df)
    return pd.concat(morceaux, ignore_index=True)


# =============================================================================
# SILVER : nettoyage et typage (pandas)
# =============================================================================
def m2_en_ha(serie):
    return pd.to_numeric(serie.replace("", None)) / 10_000


def construire_silver_feux(bronze):
    df = pd.DataFrame({
        "annee": pd.to_numeric(bronze["Année"].str.strip()).astype("Int64"),
        "numero": bronze["Numéro"].str.strip(),
        "departement": bronze["Département"].str.strip().str.zfill(2),
        "code_insee": bronze["Code INSEE"].str.strip(),
        "commune": bronze["Nom de la commune"].str.strip(),
        "date_heure_alerte": pd.to_datetime(bronze["Date de première alerte"]),
        "surface_ha": m2_en_ha(bronze["Surface parcourue (m2)"]),
        "surface_foret_ha": m2_en_ha(bronze["Surface forêt (m2)"]),
        "precision_surfaces": bronze["Précision des surfaces"].replace("", None),
        "nature": bronze["Nature"].replace("", None),
    })
    df["date_alerte"] = df["date_heure_alerte"].dt.normalize()
    df["cle_feu"] = df["annee"].astype(str) + "-" + df["numero"]

    controles = {
        "Cle (Année, Numéro) toujours renseignee": df["numero"].ne("").all() and df["annee"].notna().all(),
        "Cle (Année, Numéro) unique": df["cle_feu"].is_unique,
        "Date d'alerte lisible pour chaque feu": df["date_heure_alerte"].notna().all(),
        "Année de la cle = année de la date": (df["annee"] == df["date_alerte"].dt.year).all(),
        "Surface parcourue >= 0": df["surface_ha"].fillna(0).ge(0).all(),
    }
    return df, controles


def construire_silver_mdf(bronze):
    # Harmonisation : la colonne du nom s'appelle dep_nom (2024-2025) ou nom_dep (2026).
    nom = pd.Series("", index=bronze.index)
    for colonne in ("dep_nom", "nom_dep"):
        if colonne in bronze:
            nom = nom.where(nom.ne(""), bronze[colonne].fillna(""))
    publication = pd.to_datetime(bronze["date"], utc=True).dt.tz_convert("Europe/Paris")
    df = pd.DataFrame({
        "departement": bronze["num_dep"].str.strip().str.zfill(2),
        "nom_departement": nom.str.strip(),
        "date_heure_publication": publication.dt.tz_localize(None),
        "date_publication": publication.dt.tz_localize(None).dt.normalize(),
        "niveau_j1": pd.to_numeric(bronze["niveau_j1"]).astype("Int64"),
        "niveau_j2": pd.to_numeric(bronze["niveau_j2"]).astype("Int64"),
        "fichier_source": bronze["_fichier_source"],
    })
    # Le bulletin publie le jour J annonce le niveau de J+1 (niveau_j1).
    df["date_validite_j1"] = df["date_publication"] + pd.Timedelta(days=1)

    controles = {
        "Un seul bulletin par departement et par jour": not df.duplicated(["departement", "date_publication"]).any(),
        "Niveaux J1 et J2 entre 1 et 4": df["niveau_j1"].between(1, 4).all() and df["niveau_j2"].between(1, 4).all(),
        "Nom de departement toujours renseigne": df["nom_departement"].notna().all() and df["nom_departement"].ne("").all(),
    }
    return df, controles


# =============================================================================
# GOLD : tables metier (SQL dans DuckDB)
# =============================================================================
# Couverture BDIFF : l'export dit couvrir 2015-2025, mais certaines annees n'ont
# AUCUN feu (2024 notamment). On ne sait pas si c'est un vrai zero ou un trou de
# saisie : on ne compte un jour "sans feu = 0" que si son annee a au moins un feu.
SQL_GOLD = f"""
CREATE OR REPLACE TABLE gold_feux_loiret AS
SELECT
    f.cle_feu, f.annee, f.numero, f.code_insee, f.commune,
    f.date_heure_alerte, CAST(f.date_alerte AS DATE) AS date_alerte,
    month(f.date_alerte) AS mois,
    f.surface_ha, f.surface_foret_ha, f.precision_surfaces, f.nature,
    m.niveau_j1 AS niveau_j1_du_jour   -- vide avant 2024 (pas de Meteo des forets)
FROM silver_feux f
LEFT JOIN silver_mdf m
       ON m.departement = f.departement AND m.date_validite_j1 = f.date_alerte
WHERE f.departement = '{DEPARTEMENT}'
ORDER BY f.date_heure_alerte;

CREATE OR REPLACE TABLE gold_risque_jour_loiret AS
WITH feux_jour AS (
    SELECT date_alerte, count(*) AS nb_feux, sum(surface_ha) AS surface_ha
    FROM silver_feux WHERE departement = '{DEPARTEMENT}'
    GROUP BY date_alerte
),
annees_couvertes AS (
    SELECT DISTINCT annee FROM silver_feux WHERE departement = '{DEPARTEMENT}'
)
SELECT
    CAST(m.date_validite_j1 AS DATE) AS date,
    year(m.date_validite_j1) AS annee,
    m.niveau_j1,
    a.annee IS NOT NULL AS couverture_bdiff_confirmee,
    CASE WHEN a.annee IS NOT NULL THEN coalesce(fj.nb_feux, 0) END AS nb_feux,
    CASE WHEN a.annee IS NOT NULL THEN round(coalesce(fj.surface_ha, 0), 4) END AS surface_ha,
    CASE WHEN a.annee IS NOT NULL THEN coalesce(fj.nb_feux, 0) > 0 END AS jour_avec_feu
FROM silver_mdf m
LEFT JOIN feux_jour fj ON fj.date_alerte = m.date_validite_j1
LEFT JOIN annees_couvertes a ON a.annee = year(m.date_validite_j1)
WHERE m.departement = '{DEPARTEMENT}'
ORDER BY date;

CREATE OR REPLACE TABLE gold_niveaux_departements AS
SELECT
    CAST(date_validite_j1 AS DATE) AS date,
    year(date_validite_j1) AS annee,
    departement, nom_departement, niveau_j1,
    departement = '{DEPARTEMENT}' AS est_loiret
FROM silver_mdf
ORDER BY date, departement;
"""


def controler_gold(con, nb_feux_silver_45):
    def val(sql):
        return con.execute(sql).fetchone()[0]

    return {
        "gold_feux_loiret : tous les feux du Loiret conserves":
            val("SELECT count(*) FROM gold_feux_loiret") == nb_feux_silver_45,
        "gold_risque_jour_loiret : une ligne par jour":
            val("SELECT count(*) = count(DISTINCT date) FROM gold_risque_jour_loiret"),
        "gold_risque_jour_loiret : aucun zero hors couverture":
            val("SELECT count(*) FROM gold_risque_jour_loiret "
                "WHERE NOT couverture_bdiff_confirmee AND nb_feux IS NOT NULL") == 0,
        "gold_risque_jour_loiret : feux 2025 tous retrouves (saison MdF)":
            val("SELECT sum(nb_feux) FROM gold_risque_jour_loiret WHERE annee = 2025")
            == val("SELECT count(*) FROM gold_feux_loiret f WHERE annee = 2025 AND "
                   "date_alerte BETWEEN (SELECT min(date) FROM gold_risque_jour_loiret WHERE annee = 2025) "
                   "AND (SELECT max(date) FROM gold_risque_jour_loiret WHERE annee = 2025)"),
        "gold_niveaux_departements : une ligne par jour et departement":
            val("SELECT count(*) = count(DISTINCT (date, departement)) FROM gold_niveaux_departements"),
    }


def afficher(titre, controles):
    print(f"\nControles {titre} :")
    for nom, ok in controles.items():
        print(f"  [{'OK' if ok else 'ECHEC'}] {nom}")
    return all(controles.values())


def main():
    parser = argparse.ArgumentParser(description="Pipeline Bronze -> Silver -> Gold (DuckDB).")
    parser.add_argument("--brutes", type=Path, default=RACINE / "data" / "brutes",
                        help="Dossier des donnees brutes (contient bdiff/ et météo-des-forêts/).")
    args = parser.parse_args()

    chemin_bdiff = args.brutes / "bdiff" / "Incendies.csv"
    fichiers_mdf = sorted((args.brutes / "météo-des-forêts").glob("mdf_*.csv"))
    if not chemin_bdiff.exists() or not fichiers_mdf:
        sys.exit(f"Fichiers bruts introuvables dans {args.brutes}")

    CHEMIN_ENTREPOT.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(CHEMIN_ENTREPOT))
    maintenant = datetime.now().replace(microsecond=0)

    # --- Bronze --------------------------------------------------------------
    bronze_bdiff = lire_bronze_bdiff(chemin_bdiff)
    bronze_mdf = lire_bronze_mdf(fichiers_mdf)
    for df in (bronze_bdiff, bronze_mdf):
        df["_date_chargement"] = maintenant
    con.execute("CREATE OR REPLACE TABLE bronze_bdiff AS SELECT * FROM bronze_bdiff")
    con.execute("CREATE OR REPLACE TABLE bronze_mdf AS SELECT * FROM bronze_mdf")
    print(f"BRONZE  bronze_bdiff : {len(bronze_bdiff)} lignes ({chemin_bdiff.name})")
    print(f"BRONZE  bronze_mdf   : {len(bronze_mdf)} lignes "
          f"({', '.join(f.name for f in fichiers_mdf)})")

    # --- Silver --------------------------------------------------------------
    silver_feux, ctrl_feux = construire_silver_feux(bronze_bdiff)
    silver_mdf, ctrl_mdf = construire_silver_mdf(bronze_mdf)
    ok = afficher("silver_feux", ctrl_feux) & afficher("silver_mdf", ctrl_mdf)
    if not ok:
        sys.exit("Controle Silver en echec : arret avant la couche Gold.")
    con.execute("CREATE OR REPLACE TABLE silver_feux AS SELECT * FROM silver_feux")
    con.execute("CREATE OR REPLACE TABLE silver_mdf AS SELECT * FROM silver_mdf")
    annees = sorted(silver_feux["annee"].unique())
    print(f"\nSILVER  silver_feux : {len(silver_feux)} feux, années présentes : "
          f"{', '.join(map(str, annees))}")
    print(f"SILVER  silver_mdf  : {len(silver_mdf)} bulletins, "
          f"{silver_mdf['departement'].nunique()} départements, "
          f"du {silver_mdf['date_publication'].min().date()} au {silver_mdf['date_publication'].max().date()}")

    # --- Gold ----------------------------------------------------------------
    con.execute(SQL_GOLD)
    nb_45 = int((silver_feux["departement"] == DEPARTEMENT).sum())
    if not afficher("Gold", controler_gold(con, nb_45)):
        sys.exit("Controle Gold en echec : CSV non ecrits.")

    DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)
    print()
    for table in ("gold_feux_loiret", "gold_risque_jour_loiret", "gold_niveaux_departements"):
        df = con.execute(f"SELECT * FROM {table}").df()
        sortie = DOSSIER_RESULTATS / f"{table}.csv"
        df.to_csv(sortie, index=False, sep=";", decimal=",", encoding="utf-8")
        print(f"GOLD    {table} : {len(df)} lignes -> {sortie.relative_to(RACINE)}")

    print("\nBilan Loiret par niveau J1 (jours à couverture BDIFF confirmée) :")
    print(con.execute("""
        SELECT niveau_j1, count(*) AS jours, sum(jour_avec_feu::INT)::INT AS jours_avec_feu,
               sum(nb_feux)::INT AS feux
        FROM gold_risque_jour_loiret WHERE couverture_bdiff_confirmee
        GROUP BY niveau_j1 ORDER BY niveau_j1""").df().to_string(index=False))
    con.close()
    print(f"\nEntrepôt : {CHEMIN_ENTREPOT.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
