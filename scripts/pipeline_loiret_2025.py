"""
Ticket #33 - Pipeline Loiret : table jour x departement (Loiret, saison 2025).

But : comparer, jour par jour, le niveau de danger annonce par la Meteo des forets
aux incendies enregistres dans BDIFF, en distinguant zero et couverture inconnue.

Entrees (chemins relatifs a la racine du depot) :
  - data/brutes/bdiff/Incendies.csv              (export BDIFF, 1 ligne = 1 feu)
  - data/brutes/météo-des-forêts/mdf_2025..csv   (1 ligne = 1 publication x 1 departement)

Sortie :
  - resultats/mart_risque_departement_jour_45_2025.csv  (1 ligne = 1 jour x Loiret)

Relance : depuis la racine du depot, `python scripts/pipeline_loiret_2025.py`
Dependance : pandas uniquement.
"""

import argparse
import sys
from datetime import date
from pathlib import Path

import pandas as pd

# --- Parametres -------------------------------------------------------------
RACINE = Path(__file__).resolve().parents[1]   # dossier du depot
CHEMIN_BDIFF = RACINE / "data" / "brutes" / "bdiff" / "Incendies.csv"
CHEMIN_MDF = RACINE / "data" / "brutes" / "météo-des-forêts" / "mdf_2025..csv"
CHEMIN_SORTIE = RACINE / "resultats" / "mart_risque_departement_jour_45_2025.csv"

DEPARTEMENT = "45"
ANNEE = 2025


# --- Etape 1 : charger BDIFF (1 ligne = 1 feu) ------------------------------
def charger_bdiff(chemin):
    # L'export commence par quelques lignes de resume : on cherche la ligne d'en-tete.
    with open(chemin, encoding="utf-8") as f:
        lignes = [f.readline() for _ in range(10)]
    ligne_entete = next(i for i, l in enumerate(lignes) if "Code INSEE" in l)

    df = pd.read_csv(chemin, sep=";", skiprows=ligne_entete, dtype=str, encoding="utf-8")
    df["departement"] = df["Département"].str.strip().str.zfill(2)
    df["date_alerte"] = pd.to_datetime(df["Date de première alerte"]).dt.normalize()
    df["surface_ha"] = pd.to_numeric(df["Surface parcourue (m2)"]) / 10_000

    df = df[(df["departement"] == DEPARTEMENT) & (df["date_alerte"].dt.year == ANNEE)]
    cles = df[["Année", "Numéro"]].apply(lambda colonne: colonne.str.strip())
    if (cles.isna() | cles.eq("")).any().any():
        raise ValueError("BDIFF : clé (Année, Numéro) manquante.")
    doublons = cles.duplicated(keep=False)
    if doublons.any():
        raise ValueError(
            f"BDIFF : {doublons.sum()} lignes ont une clé (Année, Numéro) dupliquée."
        )
    return df[["Année", "Numéro", "date_alerte", "surface_ha"]]


# --- Etape 2 : charger la Meteo des forets (1 ligne = 1 publication x 1 dep.) -
def charger_mdf(chemin):
    df = pd.read_csv(chemin, sep=None, engine="python", dtype=str)
    df["departement"] = df["num_dep"].str.strip().str.zfill(2)

    # Horodatage en UTC -> heure de Paris, puis on garde le jour de publication.
    publication = pd.to_datetime(df["date"], utc=True).dt.tz_convert("Europe/Paris")
    df["date_publication"] = publication.dt.tz_localize(None).dt.normalize()

    # Le bulletin publie le jour J vaut pour J+1 (niveau_j1) et J+2 (niveau_j2).
    df["niveau_j1"] = pd.to_numeric(df["niveau_j1"])
    df["niveau_j2"] = pd.to_numeric(df["niveau_j2"])
    return df[df["departement"] == DEPARTEMENT]


# --- Etape 3 : construire la table jour x departement ----------------------
def appliquer_couverture_bdiff(table, couverture):
    if couverture is None:
        table["couverture_bdiff_confirmee"] = False
    else:
        debut, fin = couverture
        table["couverture_bdiff_confirmee"] = table["date"].between(debut, fin)

    zero_confirme = table["couverture_bdiff_confirmee"] & table["nb_feux"].isna()
    table.loc[zero_confirme, ["nb_feux", "surface_ha"]] = 0
    table["nb_feux"] = table["nb_feux"].astype("Int64")
    table["surface_ha"] = table["surface_ha"].round(4)
    table["jour_avec_feu"] = table["nb_feux"].gt(0)
    return table


def construire_table(feux, mdf, couverture=None):
    # 3a. Calendrier de reference = jours couverts par un niveau J1.
    j1 = mdf[["date_publication", "niveau_j1"]].copy()
    j1["date"] = j1["date_publication"] + pd.Timedelta(days=1)
    j1 = j1.rename(columns={"date_publication": "date_publication_j1"})

    # 3b. Niveau J2 annonce la veille pour ce meme jour (information complementaire).
    j2 = mdf[["date_publication", "niveau_j2"]].copy()
    j2["date"] = j2["date_publication"] + pd.Timedelta(days=2)
    j2 = j2[["date", "niveau_j2"]]

    # 3c. Feux agreges par jour AVANT la jointure (evite de dupliquer un jour).
    feux_jour = (
        feux.groupby("date_alerte")
        .agg(nb_feux=("Numéro", "count"), surface_ha=("surface_ha", "sum"))
        .reset_index()
        .rename(columns={"date_alerte": "date"})
    )

    table = j1.merge(j2, on="date", how="left").merge(feux_jour, on="date", how="left")

    table = appliquer_couverture_bdiff(table, couverture)
    table["departement"] = DEPARTEMENT
    # Le 1er jour n'a pas de J2 (aucun bulletin la veille) : valeur vide, pas 0.
    table["niveau_j2"] = table["niveau_j2"].astype("Int64")

    colonnes = ["date", "departement", "niveau_j1", "niveau_j2", "date_publication_j1",
                "nb_feux", "surface_ha", "jour_avec_feu", "couverture_bdiff_confirmee"]
    return table[colonnes].sort_values("date").reset_index(drop=True)


# --- Etape 4 : controles qualite -------------------------------------------
def controler(table, feux):
    debut, fin = table["date"].min(), table["date"].max()
    feux_dans_periode = feux[feux["date_alerte"].between(debut, fin)]
    nb_jours_attendus = (fin - debut).days + 1

    controles = {
        "Une seule ligne par jour": table["date"].is_unique,
        "Aucun jour manquant dans le calendrier": len(table) == nb_jours_attendus,
        "Niveau J1 renseigne pour chaque jour": table["niveau_j1"].notna().all(),
        "Niveaux J1 compris entre 1 et 4": table["niveau_j1"].between(1, 4).all(),
        "Tous les feux 2025 sont dans la periode": len(feux_dans_periode) == len(feux),
        "Nombre de feux conserve": table["nb_feux"].sum() == len(feux),
        "Surface conservee": abs(table["surface_ha"].sum() - feux["surface_ha"].sum()) < 1e-6,
        "Aucun zéro hors couverture BDIFF confirmée": not (
            table["nb_feux"].eq(0) & ~table["couverture_bdiff_confirmee"]
        ).any(),
    }
    print("\nControles :")
    for nom, ok in controles.items():
        print(f"  [{'OK' if ok else 'ECHEC'}] {nom}")
    return all(controles.values())


def main():
    parser = argparse.ArgumentParser(description="Construit la table jour × Loiret 2025.")
    parser.add_argument("--bdiff-debut", type=date.fromisoformat, metavar="AAAA-MM-JJ")
    parser.add_argument("--bdiff-fin", type=date.fromisoformat, metavar="AAAA-MM-JJ")
    parser.add_argument("--bdiff-reference", help="Référence de l'export et de sa couverture.")
    args = parser.parse_args()
    couverture = None
    if args.bdiff_debut is not None or args.bdiff_fin is not None or args.bdiff_reference:
        if not (args.bdiff_debut and args.bdiff_fin and (args.bdiff_reference or "").strip()):
            parser.error("Renseigner ensemble les deux dates BDIFF et leur référence.")
        if args.bdiff_debut > args.bdiff_fin:
            parser.error("La date de début BDIFF doit précéder ou égaler la date de fin.")
        couverture = (pd.Timestamp(args.bdiff_debut), pd.Timestamp(args.bdiff_fin))

    feux = charger_bdiff(CHEMIN_BDIFF)
    mdf = charger_mdf(CHEMIN_MDF)
    print(f"BDIFF {ANNEE}, departement {DEPARTEMENT} : {len(feux)} feux, "
          f"{feux['surface_ha'].sum():.3f} ha")
    print(f"Meteo des forets {ANNEE}, departement {DEPARTEMENT} : {len(mdf)} bulletins")

    table = construire_table(feux, mdf, couverture)
    print(f"\nTable : {len(table)} jours, du {table['date'].min().date()} "
          f"au {table['date'].max().date()}, dont {table['jour_avec_feu'].sum()} avec feu")
    jours_couverts = table.loc[table["couverture_bdiff_confirmee"]]
    print(f"Couverture BDIFF : {len(jours_couverts)} jours confirmés, "
          f"{len(table) - len(jours_couverts)} jours non confirmés.")
    if couverture is not None:
        print(f"Couverture déclarée : {args.bdiff_debut} au {args.bdiff_fin}. "
              f"Référence : {args.bdiff_reference}")
    if jours_couverts.empty:
        print("Bilan par niveau J1 non calculé : aucun jour à couverture BDIFF confirmée.")
    else:
        bilan = jours_couverts.groupby("niveau_j1").agg(
            jours=("date", "count"),
            jours_avec_feu=("jour_avec_feu", "sum"),
            feux=("nb_feux", "sum"),
        )
        print("\nRépartition par niveau J1 sur les jours à couverture BDIFF confirmée :")
        print(bilan.to_string())

    if not controler(table, feux):
        sys.exit("Au moins un controle a echoue : table non ecrite.")

    CHEMIN_SORTIE.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(CHEMIN_SORTIE, index=False, sep=";", encoding="utf-8")
    print(f"\nTable ecrite : {CHEMIN_SORTIE.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
