"""
Pipeline Bronze -> Silver -> Gold (BDIFF + Meteo des forets + IFM Copernicus), entrepot DuckDB.

Pourquoi trois couches :
  - Bronze : copie fidele des fichiers sources, sans rien corriger.
             On ajoute seulement le nom du fichier et la date de chargement (tracabilite).
  - Silver : donnees propres et typees (dates, nombres, codes departement harmonises),
             avec controles qualite (cle unique, doublons, valeurs autorisees).
  - Gold   : tables metier pretes pour Power BI, construites en SQL (jointures).

Choix techniques (retour de la prof + decision du 30/11) : pandas pour preparer,
DuckDB comme entrepot, SQL pour les jointures, Power BI pour afficher.

Pourquoi l'IFM Copernicus : Meteo des forets n'existe que depuis 2024 dans nos donnees
(2025 = 9 feux seulement). L'IFM (indice feu meteo, Fire Weather Index) Copernicus
existe chaque jour depuis 2006 : on peut le croiser avec les 163 feux BDIFF 2006-2025.

Entrees :
  - <brutes>/bdiff/incendies_45_2006-2025.csv  export BDIFF Loiret 2006-2025 (163 feux)
  - <brutes>/météo-des-forêts/mdf_AAAA..csv    1 ligne = 1 bulletin x 1 departement
  - GRIB Copernicus listes dans docs/sources/manifeste_copernicus.csv (ticket #14 :
    2006-2025, 92 points, 7 indices du systeme FWI), chemins relatifs au depot

Sorties :
  - data/entrepot.duckdb                l'entrepot (toutes les tables des 3 couches)
  - resultats/gold_*.csv                les tables Gold pour Power BI
                                        (separateur ;, virgule decimale, UTF-8)

Relance, depuis la racine du depot :  python scripts/pipeline_medaillon.py
Autre dossier brut :                  python scripts/pipeline_medaillon.py --brutes "C:/.../brutes"
Dependances : pandas, duckdb, eccodes (lecture GRIB, via scripts/controler_copernicus.py).
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

import duckdb
import pandas as pd

# Lecture des GRIB et empreinte MD5 : on reutilise le module de controle du ticket #14.
from controler_copernicus import INDICES, empreinte_md5, lire_grib

RACINE = Path(__file__).resolve().parents[1]
CHEMIN_ENTREPOT = RACINE / "data" / "entrepot.duckdb"
CHEMIN_MANIFESTE = RACINE / "docs" / "sources" / "manifeste_copernicus.csv"
DOSSIER_RESULTATS = RACINE / "resultats"
DEPARTEMENT = "45"
FICHIER_BDIFF = "incendies_45_2006-2025.csv"

# Points Copernicus retenus pour le Loiret : rectangle 47,35-48,20 N / 1,6-3,2 E
# (meme emprise que les GRIB du Loiret de Thanael), soit 20 des 92 points de la grille.
# L'IFM "Loiret" d'un jour = moyenne de ces 20 points (on garde aussi le maximum).
EMPRISE_LOIRET = {"lat_min": 47.35, "lat_max": 48.20, "lon_min": 1.6, "lon_max": 3.2}
NB_POINTS_GRILLE = 92
NB_POINTS_LOIRET = 20

# Classes de danger EFFIS sur l'IFM : (code, libelle, borne basse incluse, borne haute exclue).
CLASSES_IFM = [
    (1, "Faible", 0.0, 11.2),
    (2, "Modéré", 11.2, 21.3),
    (3, "Élevé", 21.3, 38.0),
    (4, "Très élevé", 38.0, 50.0),
    (5, "Extrême", 50.0, None),
]
# Seuils IFM simules pour declencher le dispositif renforce (2e question du SDIS).
SEUILS_IFM = [5.2, 11.2, 15.0, 21.3, 30.0, 38.0, 50.0]

TABLES_GOLD = ["gold_feux_loiret", "gold_risque_jour_loiret", "gold_niveaux_departements",
               "gold_ifm_jour_loiret", "gold_synthese_classes_ifm", "gold_seuils_ifm"]


# =============================================================================
# BRONZE : copie fidele
# =============================================================================
def lire_bronze_bdiff(chemin):
    """L'export BDIFF commence par des lignes de resume avant l'en-tete. Tout en texte."""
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


def lire_bronze_copernicus():
    """Lit les GRIB du manifeste (ticket #14). On n'accepte que des fichiers au statut OK,
    et on verifie que chaque fichier est bien celui qui a ete controle (meme MD5).
    1 ligne = 1 indice x 1 jour x 1 point de grille (valeurs telles que lues).
    On garde les 7 indices FWI : le fichier janvier-juin 2025 en contient 7 autres,
    hors perimetre (deja signale dans le manifeste)."""
    manifeste = pd.read_csv(CHEMIN_MANIFESTE, sep=";", dtype=str, keep_default_na=False)
    if (manifeste["statut"] != "OK").any():
        sys.exit("Manifeste Copernicus : au moins un fichier n'est pas au statut OK.")
    morceaux = []
    for ligne in manifeste.sort_values("debut").itertuples():
        chemin = RACINE / ligne.chemin
        if not chemin.exists():
            sys.exit(f"GRIB Copernicus introuvable : {ligne.chemin}")
        if empreinte_md5(chemin) != ligne.md5:
            sys.exit(f"GRIB Copernicus different de celui controle (MD5) : {ligne.chemin}")
        df = lire_grib(chemin)[0]
        df = df[df["variable"].isin(INDICES)].copy()
        df["_fichier_source"] = ligne.fichier
        morceaux.append(df)
    return pd.concat(morceaux, ignore_index=True), list(manifeste["fichier"])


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


def construire_silver_ifm(bronze):
    """1 ligne = 1 jour x 1 point de grille, les 7 indices en colonnes.
    La date est celle de validite de l'indice (midi du jour, cf. controler_copernicus.py)."""
    df = bronze.pivot_table(index=["date", "lat", "lon"], columns="variable",
                            values="valeur", aggfunc="first").reset_index()
    df.columns.name = None
    df = df.rename(columns={"fwinx": "ifm", "ffmcode": "ffmc", "dufmcode": "dmc",
                            "drtcode": "dc", "infsinx": "isi", "fbupinx": "bui",
                            "fdsrte": "dsr"})
    df["date"] = pd.to_datetime(df["date"])
    e = EMPRISE_LOIRET
    df["point_loiret"] = (df["lat"].between(e["lat_min"], e["lat_max"])
                          & df["lon"].between(e["lon_min"], e["lon_max"]))
    indices = ["ifm", "ffmc", "dmc", "dc", "isi", "bui", "dsr"]
    df = df[["date", "lat", "lon", "point_loiret"] + indices]

    jours_attendus = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    points_par_jour = df.groupby("date").size()
    points_loiret = df.loc[df["point_loiret"], ["lat", "lon"]].drop_duplicates()
    controles = {
        "Un seul enregistrement par jour et par point": not df.duplicated(["date", "lat", "lon"]).any(),
        f"{NB_POINTS_GRILLE} points chaque jour": bool((points_par_jour == NB_POINTS_GRILLE).all()),
        "Aucun jour manquant entre la premiere et la derniere date":
            len(points_par_jour) == len(jours_attendus),
        f"{NB_POINTS_LOIRET} points dans l'emprise du Loiret": len(points_loiret) == NB_POINTS_LOIRET,
        "Aucune valeur d'indice manquante": bool(df[indices].notna().all().all()),
        "IFM >= 0": bool(df["ifm"].ge(0).all()),
    }
    return df, controles


def construire_ref_classes_ifm():
    return pd.DataFrame(CLASSES_IFM, columns=["classe_code", "classe_libelle",
                                              "borne_basse", "borne_haute"])


# =============================================================================
# GOLD : tables metier (SQL dans DuckDB)
# =============================================================================
# Couverture BDIFF : certaines annees de l'export 2006-2025 n'ont AUCUN feu
# (2007, 2008, 2012, 2013, 2024). On ne sait pas si c'est un vrai zero ou un trou
# de saisie : on ne compte un jour "sans feu = 0" que si son annee a au moins un feu.
SQL_GOLD = f"""
-- IFM journalier du Loiret : moyenne (et maximum) des 20 points de l'emprise.
CREATE OR REPLACE TABLE silver_ifm_loiret_jour AS
SELECT CAST(date AS DATE) AS date,
       avg(ifm) AS ifm_moyen, max(ifm) AS ifm_max, min(ifm) AS ifm_min,
       count(*) AS nb_points
FROM silver_ifm
WHERE point_loiret
GROUP BY 1;

CREATE OR REPLACE TABLE gold_feux_loiret AS
SELECT
    f.cle_feu, f.annee, f.numero, f.code_insee, f.commune,
    f.date_heure_alerte, CAST(f.date_alerte AS DATE) AS date_alerte,
    month(f.date_alerte) AS mois,
    f.surface_ha, f.surface_foret_ha, f.precision_surfaces, f.nature,
    m.niveau_j1 AS niveau_j1_du_jour,   -- vide avant 2024 (pas de Meteo des forets)
    i.ifm_moyen AS ifm_moyen_du_jour,   -- non arrondi : classes et seuils sur la valeur exacte
    c.classe_code AS classe_ifm_code_du_jour,
    c.classe_libelle AS classe_ifm_du_jour
FROM silver_feux f
LEFT JOIN silver_mdf m
       ON m.departement = f.departement AND m.date_validite_j1 = f.date_alerte
LEFT JOIN silver_ifm_loiret_jour i ON i.date = CAST(f.date_alerte AS DATE)
LEFT JOIN ref_classes_ifm c
       ON i.ifm_moyen >= c.borne_basse AND (c.borne_haute IS NULL OR i.ifm_moyen < c.borne_haute)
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

-- 1 ligne = 1 jour 2006-2025 : IFM du Loiret, classe de danger et feux du jour.
CREATE OR REPLACE TABLE gold_ifm_jour_loiret AS
WITH feux_jour AS (
    SELECT CAST(date_alerte AS DATE) AS date, count(*) AS nb_feux, sum(surface_ha) AS surface_ha
    FROM silver_feux WHERE departement = '{DEPARTEMENT}'
    GROUP BY 1
),
annees_couvertes AS (
    SELECT DISTINCT annee FROM silver_feux WHERE departement = '{DEPARTEMENT}'
),
mdf_45 AS (
    SELECT CAST(date_validite_j1 AS DATE) AS date, niveau_j1
    FROM silver_mdf WHERE departement = '{DEPARTEMENT}'
)
SELECT
    i.date,
    year(i.date) AS annee,
    month(i.date) AS mois,
    i.ifm_moyen,                        -- non arrondi : classes et seuils sur la valeur exacte
    i.ifm_max,
    c.classe_code,
    c.classe_libelle AS classe_ifm,
    a.annee IS NOT NULL AS couverture_bdiff_confirmee,
    CASE WHEN a.annee IS NOT NULL THEN coalesce(fj.nb_feux, 0) END AS nb_feux,
    CASE WHEN a.annee IS NOT NULL THEN round(coalesce(fj.surface_ha, 0), 4) END AS surface_ha,
    CASE WHEN a.annee IS NOT NULL THEN coalesce(fj.nb_feux, 0) > 0 END AS jour_avec_feu,
    m.niveau_j1 AS niveau_mdf_j1        -- seulement 2024-2025 (pas de Meteo des forets avant)
FROM silver_ifm_loiret_jour i
JOIN ref_classes_ifm c
  ON i.ifm_moyen >= c.borne_basse AND (c.borne_haute IS NULL OR i.ifm_moyen < c.borne_haute)
LEFT JOIN feux_jour fj ON fj.date = i.date
LEFT JOIN annees_couvertes a ON a.annee = year(i.date)
LEFT JOIN mdf_45 m ON m.date = i.date
ORDER BY i.date;

-- Par classe de danger IFM : sur les seuls jours dont l'annee est couverte par BDIFF.
CREATE OR REPLACE TABLE gold_synthese_classes_ifm AS
WITH t AS (
    SELECT classe_code, classe_ifm, count(*) AS jours,
           sum(jour_avec_feu::INT) AS jours_avec_feu,
           sum(nb_feux) AS feux, sum(surface_ha) AS surface_ha
    FROM gold_ifm_jour_loiret
    WHERE couverture_bdiff_confirmee
    GROUP BY 1, 2
)
SELECT classe_code, classe_ifm, jours, jours_avec_feu, feux,
       round(surface_ha, 1) AS surface_ha,
       round(100.0 * jours_avec_feu / jours, 1) AS taux_jours_avec_feu_pct,
       round(100.0 * feux / sum(feux) OVER (), 1) AS part_des_feux_pct
FROM t
ORDER BY classe_code;

-- Simulation : si on declenche le dispositif renforce les jours ou IFM >= seuil.
CREATE OR REPLACE TABLE gold_seuils_ifm AS
WITH jours AS (
    SELECT * FROM gold_ifm_jour_loiret WHERE couverture_bdiff_confirmee
),
nb_annees AS (SELECT count(DISTINCT annee) AS n FROM jours),
seuils AS (SELECT unnest({SEUILS_IFM}) AS seuil_ifm)
SELECT
    s.seuil_ifm,
    (SELECT n FROM nb_annees) AS nb_annees_couvertes,
    round(count(*) FILTER (WHERE j.ifm_moyen >= s.seuil_ifm) / (SELECT n FROM nb_annees), 1)
        AS jours_renforces_par_an,
    round(100.0 * count(*) FILTER (WHERE j.ifm_moyen >= s.seuil_ifm) / count(*), 1)
        AS part_jours_renforces_pct,
    coalesce(sum(j.nb_feux) FILTER (WHERE j.ifm_moyen >= s.seuil_ifm), 0) AS feux_couverts,
    round(100.0 * coalesce(sum(j.nb_feux) FILTER (WHERE j.ifm_moyen >= s.seuil_ifm), 0)
          / sum(j.nb_feux), 1) AS part_feux_couverts_pct,
    round(100.0 * count(*) FILTER (WHERE j.ifm_moyen >= s.seuil_ifm AND NOT j.jour_avec_feu)
          / nullif(count(*) FILTER (WHERE j.ifm_moyen >= s.seuil_ifm), 0), 1)
        AS jours_renforces_sans_feu_pct
FROM seuils s CROSS JOIN jours j
GROUP BY s.seuil_ifm
ORDER BY s.seuil_ifm;
"""


def controler_gold(con, nb_feux_silver_45):
    def val(sql):
        return con.execute(sql).fetchone()[0]

    return {
        "gold_feux_loiret : tous les feux du Loiret conserves":
            val("SELECT count(*) FROM gold_feux_loiret") == nb_feux_silver_45,
        "gold_feux_loiret : chaque feu a un IFM et une classe":
            val("SELECT count(*) FROM gold_feux_loiret WHERE ifm_moyen_du_jour IS NULL "
                "OR classe_ifm_du_jour IS NULL") == 0,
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
        "gold_ifm_jour_loiret : une ligne par jour, sans trou":
            val("SELECT count(*) = count(DISTINCT date) AND count(*) = "
                "date_diff('day', min(date), max(date)) + 1 FROM gold_ifm_jour_loiret"),
        "gold_ifm_jour_loiret : 20 points dans chaque moyenne":
            val(f"SELECT min(nb_points) = {NB_POINTS_LOIRET} AND max(nb_points) = {NB_POINTS_LOIRET} "
                "FROM silver_ifm_loiret_jour"),
        "gold_ifm_jour_loiret : tous les feux retrouves":
            val("SELECT sum(nb_feux) FROM gold_ifm_jour_loiret") == nb_feux_silver_45,
        "gold_ifm_jour_loiret : aucun zero hors couverture":
            val("SELECT count(*) FROM gold_ifm_jour_loiret "
                "WHERE NOT couverture_bdiff_confirmee AND nb_feux IS NOT NULL") == 0,
        "gold_synthese_classes_ifm : somme des feux = feux du Loiret":
            val("SELECT sum(feux) FROM gold_synthese_classes_ifm") == nb_feux_silver_45,
    }


def ecrire_table(con, nom, df):
    """Ecrit un DataFrame pandas dans l'entrepot. On l'enregistre sous un nom temporaire :
    avec "SELECT * FROM <nom>", DuckDB lirait l'ancienne table du meme nom deja presente
    dans l'entrepot (relance) au lieu du DataFrame qui vient d'etre calcule."""
    con.register("_df_a_ecrire", df)
    con.execute(f"CREATE OR REPLACE TABLE {nom} AS SELECT * FROM _df_a_ecrire")
    con.unregister("_df_a_ecrire")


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

    chemin_bdiff = args.brutes / "bdiff" / FICHIER_BDIFF
    fichiers_mdf = sorted((args.brutes / "météo-des-forêts").glob("mdf_*.csv"))
    if not chemin_bdiff.exists() or not fichiers_mdf:
        sys.exit(f"Fichiers bruts introuvables dans {args.brutes}")

    CHEMIN_ENTREPOT.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(CHEMIN_ENTREPOT))
    maintenant = datetime.now().replace(microsecond=0)

    # --- Bronze --------------------------------------------------------------
    bronze_bdiff = lire_bronze_bdiff(chemin_bdiff)
    bronze_mdf = lire_bronze_mdf(fichiers_mdf)
    bronze_copernicus, fichiers_grib = lire_bronze_copernicus()
    for df in (bronze_bdiff, bronze_mdf, bronze_copernicus):
        df["_date_chargement"] = maintenant
    ecrire_table(con, "bronze_bdiff", bronze_bdiff)
    ecrire_table(con, "bronze_mdf", bronze_mdf)
    ecrire_table(con, "bronze_copernicus", bronze_copernicus)
    print(f"BRONZE  bronze_bdiff      : {len(bronze_bdiff)} lignes ({chemin_bdiff.name})")
    print(f"BRONZE  bronze_mdf        : {len(bronze_mdf)} lignes "
          f"({', '.join(f.name for f in fichiers_mdf)})")
    print(f"BRONZE  bronze_copernicus : {len(bronze_copernicus)} lignes "
          f"({len(fichiers_grib)} fichiers GRIB du manifeste, MD5 verifies)")

    # --- Silver --------------------------------------------------------------
    silver_feux, ctrl_feux = construire_silver_feux(bronze_bdiff)
    silver_mdf, ctrl_mdf = construire_silver_mdf(bronze_mdf)
    silver_ifm, ctrl_ifm = construire_silver_ifm(bronze_copernicus)
    ref_classes_ifm = construire_ref_classes_ifm()
    ok = (afficher("silver_feux", ctrl_feux) & afficher("silver_mdf", ctrl_mdf)
          & afficher("silver_ifm", ctrl_ifm))
    if not ok:
        sys.exit("Controle Silver en echec : arret avant la couche Gold.")
    ecrire_table(con, "silver_feux", silver_feux)
    ecrire_table(con, "silver_mdf", silver_mdf)
    ecrire_table(con, "silver_ifm", silver_ifm)
    ecrire_table(con, "ref_classes_ifm", ref_classes_ifm)
    annees = sorted(int(a) for a in silver_feux["annee"].unique())
    absentes = sorted(set(range(annees[0], annees[-1] + 1)) - set(annees))
    print(f"\nSILVER  silver_feux : {len(silver_feux)} feux, {len(annees)} années avec au moins un feu "
          f"({annees[0]}-{annees[-1]}) ; années sans aucun feu dans l'export "
          f"(exclues, jamais comptées à zéro) : {', '.join(map(str, absentes)) or 'aucune'}")
    print(f"SILVER  silver_mdf  : {len(silver_mdf)} bulletins, "
          f"{silver_mdf['departement'].nunique()} départements, "
          f"du {silver_mdf['date_publication'].min().date()} au {silver_mdf['date_publication'].max().date()}")
    print(f"SILVER  silver_ifm  : {len(silver_ifm)} lignes (jour x point), "
          f"du {silver_ifm['date'].min().date()} au {silver_ifm['date'].max().date()}, "
          f"{silver_ifm.loc[silver_ifm['point_loiret'], ['lat', 'lon']].drop_duplicates().shape[0]} "
          f"points dans l'emprise du Loiret")

    # --- Gold ----------------------------------------------------------------
    con.execute(SQL_GOLD)
    nb_45 = int((silver_feux["departement"] == DEPARTEMENT).sum())
    if not afficher("Gold", controler_gold(con, nb_45)):
        sys.exit("Controle Gold en echec : CSV non ecrits.")

    DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)
    print()
    for table in TABLES_GOLD:
        df = con.execute(f"SELECT * FROM {table}").df()
        sortie = DOSSIER_RESULTATS / f"{table}.csv"
        df.to_csv(sortie, index=False, sep=";", decimal=",", encoding="utf-8")
        print(f"GOLD    {table} : {len(df)} lignes -> {sortie.relative_to(RACINE).as_posix()}")

    print("\nBilan Loiret par niveau Météo des forêts J1 (jours à couverture BDIFF confirmée) :")
    print(con.execute("""
        SELECT niveau_j1, count(*) AS jours, sum(jour_avec_feu::INT)::INT AS jours_avec_feu,
               sum(nb_feux)::INT AS feux
        FROM gold_risque_jour_loiret WHERE couverture_bdiff_confirmee
        GROUP BY niveau_j1 ORDER BY niveau_j1""").df().to_string(index=False))
    print("\nBilan Loiret par classe IFM Copernicus (années couvertes par BDIFF) :")
    print(con.execute("SELECT * FROM gold_synthese_classes_ifm").df().to_string(index=False))
    print("\nSeuils IFM simulés (jours renforcés = jours où l'IFM moyen du Loiret >= seuil) :")
    print(con.execute("SELECT * FROM gold_seuils_ifm").df().to_string(index=False))
    con.close()
    print(f"\nEntrepôt : {CHEMIN_ENTREPOT.relative_to(RACINE).as_posix()}")


if __name__ == "__main__":
    main()
