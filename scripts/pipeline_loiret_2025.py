"""
Ticket #33 - Pipeline Loiret : table jour x departement (Loiret, saison 2025).

But : comparer, jour par jour, le niveau de danger annonce par la Meteo des forets
aux incendies reellement observes dans BDIFF, en gardant les jours SANS feu.

Entrees (chemins relatifs a la racine du depot) :
  - data/brutes/bdiff/Incendies.csv              (export BDIFF, 1 ligne = 1 feu)
  - data/brutes/météo-des-forêts/mdf_2025..csv   (1 ligne = 1 publication x 1 departement)

Sortie :
  - resultats/mart_risque_departement_jour_45_2025.csv  (1 ligne = 1 jour x Loiret)

Relance : depuis la racine du depot, `python scripts/pipeline_loiret_2025.py`
Dependance : pandas uniquement.
"""

import sys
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
def construire_table(feux, mdf):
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

    # Jour couvert par les bulletins et absent de BDIFF = 0 feu observe.
    table["nb_feux"] = table["nb_feux"].fillna(0).astype(int)
    table["surface_ha"] = table["surface_ha"].fillna(0).round(4)
    table["jour_avec_feu"] = table["nb_feux"] > 0
    table["departement"] = DEPARTEMENT
    # Le 1er jour n'a pas de J2 (aucun bulletin la veille) : valeur vide, pas 0.
    table["niveau_j2"] = table["niveau_j2"].astype("Int64")

    colonnes = ["date", "departement", "niveau_j1", "niveau_j2", "date_publication_j1",
                "nb_feux", "surface_ha", "jour_avec_feu"]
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
    }
    print("\nControles :")
    for nom, ok in controles.items():
        print(f"  [{'OK' if ok else 'ECHEC'}] {nom}")
    return all(controles.values())


def main():
    feux = charger_bdiff(CHEMIN_BDIFF)
    mdf = charger_mdf(CHEMIN_MDF)
    print(f"BDIFF {ANNEE}, departement {DEPARTEMENT} : {len(feux)} feux, "
          f"{feux['surface_ha'].sum():.3f} ha")
    print(f"Meteo des forets {ANNEE}, departement {DEPARTEMENT} : {len(mdf)} bulletins")

    table = construire_table(feux, mdf)
    print(f"\nTable : {len(table)} jours, du {table['date'].min().date()} "
          f"au {table['date'].max().date()}, dont {table['jour_avec_feu'].sum()} avec feu")
    print("\nRepartition des jours par niveau J1 :")
    print(table.groupby("niveau_j1").agg(jours=("date", "count"),
                                         jours_avec_feu=("jour_avec_feu", "sum"),
                                         feux=("nb_feux", "sum")).to_string())

    if not controler(table, feux):
        sys.exit("Au moins un controle a echoue : table non ecrite.")

    CHEMIN_SORTIE.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(CHEMIN_SORTIE, index=False, sep=";", encoding="utf-8")
    print(f"\nTable ecrite : {CHEMIN_SORTIE.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
