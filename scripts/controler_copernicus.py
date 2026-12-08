"""
Ticket #14 - Controle qualite des fichiers GRIB Copernicus (CEMS, FWI historique).

But : verifier qu'un fichier GRIB telecharge depuis EWDS est complet et coherent
AVANT de l'utiliser dans le pipeline. Le module ne modifie jamais un fichier GRIB :
il le lit, il produit un bilan, et il note ce bilan dans le manifeste.

Utilisation :
  - en script : `python scripts/controler_copernicus.py` depuis la racine du depot.
    Il controle les deux fichiers 2025 de reference et met a jour le manifeste.
  - en module : le script de telechargement importe `controler_fichier` et
    `enregistrer_dans_manifeste` pour controler chaque annee telechargee.

Chemins : tous relatifs a la racine du depot (aucun chemin personnel).
Dependances : eccodes, numpy, pandas.
"""

import hashlib
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import eccodes
import numpy as np
import pandas as pd

# --- Parametres -------------------------------------------------------------
RACINE = Path(__file__).resolve().parents[1]          # dossier du depot
DOSSIER_2025 = RACINE / "data" / "raw" / "copernicus"
DOSSIER_BUI_DC = RACINE / "data" / "brutes" / "copernicus-bui-dc"   # 12 points, facultatif
CHEMIN_MANIFESTE = RACINE / "docs" / "sources" / "manifeste_copernicus.csv"

# Les deux fichiers 2025 (noms d'origine EWDS, non renommes) et leur periode.
FICHIERS_2025 = [
    ("936ba94bf6f92dd937c247c733c78419 (1).grib", date(2025, 1, 1), date(2025, 6, 30)),
    ("82ed0e77832c9b72adfc8d0f7b7ae554 (1).grib", date(2025, 7, 1), date(2025, 12, 31)),
]
# Fichier qui sert de reference pour la grille (les 92 points).
FICHIER_GRILLE = DOSSIER_2025 / FICHIERS_2025[1][0]

# Les 7 indices du systeme FWI (nom court GRIB -> nom de la requete EWDS).
INDICES = {
    "fwinx": "fire_weather_index",
    "ffmcode": "fine_fuel_moisture_code",
    "dufmcode": "duff_moisture_code",
    "drtcode": "drought_code",
    "infsinx": "initial_fire_spread_index",
    "fbupinx": "build_up_index",
    "fdsrte": "fire_daily_severity_rating",
}
NB_POINTS = 92
# Bornes larges de vraisemblance : elles servent a reperer une valeur absurde,
# pas a juger si une journee est dangereuse. Le FFMC est borne a 101 par construction.
BORNES = {"fwinx": 300, "ffmcode": 101, "dufmcode": 1000, "drtcode": 2000,
          "infsinx": 200, "fbupinx": 1000, "fdsrte": 2000}
TOLERANCE = 1e-4      # ecart admis entre deux extraits du meme produit (arrondi GRIB)


# --- Etape 1 : lire un GRIB message par message -----------------------------
def lire_grib(chemin):
    """Renvoie (tableau des valeurs, liste des variables, coordonnees des points).

    Un fichier GRIB est une suite de "messages" : 1 message = 1 variable x 1 jour,
    avec une valeur par point. On transforme tout cela en un tableau long :
    1 ligne = 1 variable x 1 jour x 1 point.
    """
    noms, jours, blocs_valeurs, variables = [], [], [], []
    empreinte_ref = lat_ref = lon_ref = None
    with open(chemin, "rb") as f:
        while True:
            msg = eccodes.codes_grib_new_from_file(f)
            if msg is None:                       # fin du fichier
                break
            try:
                variable = eccodes.codes_get(msg, "shortName")
                # Date de validite = date de reference (00:00) + echeance (12 h) :
                # la valeur vaut pour midi du meme jour, heure standard du FWI.
                reference = datetime.strptime(str(eccodes.codes_get(msg, "dataDate")), "%Y%m%d")
                jour = (reference + timedelta(hours=int(eccodes.codes_get(msg, "endStep")))).date()
                valeurs = eccodes.codes_get_values(msg).astype(float)
                # Valeurs manquantes : le GRIB les code avec une valeur speciale.
                if eccodes.codes_get(msg, "bitmapPresent"):
                    valeurs[valeurs == eccodes.codes_get(msg, "missingValue")] = np.nan
                # Empreinte de la description de grille : si elle est la meme que celle
                # du message precedent, les points sont les memes (lecture plus rapide).
                empreinte_grille = eccodes.codes_get(msg, "md5GridSection")
                if empreinte_grille != empreinte_ref:
                    lat = np.round(eccodes.codes_get_array(msg, "latitudes"), 4)
                    lon = np.round(eccodes.codes_get_array(msg, "longitudes"), 4)
            finally:
                eccodes.codes_release(msg)

            if variable not in variables:
                variables.append(variable)
            # Tous les messages d'un fichier doivent porter sur les memes points.
            if empreinte_ref is None:
                empreinte_ref, lat_ref, lon_ref = empreinte_grille, lat, lon
            elif empreinte_grille != empreinte_ref:
                raise ValueError(f"Grille differente d'un message a l'autre ({variable}, {jour})")
            noms.append(variable)
            jours.append(jour)
            blocs_valeurs.append(valeurs)
    if not noms:
        raise ValueError("Aucun message GRIB lisible")

    n = len(lat_ref)                              # nombre de points par message
    df = pd.DataFrame({
        "variable": np.repeat(noms, n),
        "date": np.repeat(np.array(jours, dtype=object), n),
        "lat": np.tile(lat_ref, len(noms)),
        "lon": np.tile(lon_ref, len(noms)),
        "valeur": np.concatenate(blocs_valeurs),
    })
    grille = set(zip(lat_ref, lon_ref))
    return df, variables, grille


# --- Etape 2 : les controles d'un fichier -----------------------------------
def controler_fichier(chemin, debut, fin, grille_reference=None, dossier_bui_dc=DOSSIER_BUI_DC):
    """Controle un fichier GRIB qui doit couvrir les jours debut -> fin (inclus).

    Renvoie un dictionnaire : nom du controle -> (statut, detail).
    Statuts : "OK", "ECHEC" (le fichier ne doit pas entrer dans le pipeline),
    "INFO" (a savoir, mais sans consequence sur la validite).
    """
    r = {}
    chemin = Path(chemin)
    if not chemin.exists() or chemin.stat().st_size == 0:
        return {"Fichier present et non vide": ("ECHEC", "absent ou vide")}, None
    r["Fichier present et non vide"] = ("OK", f"{chemin.stat().st_size} octets")

    try:
        df, variables, grille = lire_grib(chemin)
    except Exception as e:                       # fichier tronque, illisible...
        return {**r, "Lecture GRIB": ("ECHEC", str(e))}, None

    # 2a. Variables : les 7 indices doivent y etre. D'autres variables peuvent
    #     exister (cas du fichier jan-juin 2025) : on le signale, on ne garde que les 7.
    manquants = [v for v in INDICES if v not in variables]
    en_plus = [v for v in variables if v not in INDICES]
    r["Les 7 indices presents"] = ("ECHEC", f"manquants : {manquants}") if manquants else ("OK", "7/7")
    r["Variables en plus"] = (("INFO", f"{len(en_plus)} ignorees : {', '.join(en_plus)}")
                              if en_plus else ("OK", "aucune"))
    df = df[df["variable"].isin(INDICES)]

    # 2b. Dates : chaque indice a exactement un message par jour, sans trou ni doublon.
    attendues = {debut + timedelta(days=i) for i in range((fin - debut).days + 1)}
    nb_jours = len(attendues)
    nb_messages = df.groupby(["variable", "date"]).ngroups
    r["Nombre de messages"] = (("OK", f"7 x {nb_jours} = {7 * nb_jours}")
                               if nb_messages == 7 * nb_jours else
                               ("ECHEC", f"{nb_messages} au lieu de {7 * nb_jours}"))
    problemes = []
    for v in INDICES:
        dates_v = set(df.loc[df["variable"] == v, "date"])
        if dates_v and dates_v != attendues:
            problemes.append(f"{v} : {len(attendues - dates_v)} jours manquants, "
                             f"{len(dates_v - attendues)} jours hors periode")
    r[f"Dates du {debut} au {fin}, sans trou"] = (("ECHEC", " ; ".join(problemes))
                                                  if problemes else ("OK", f"{nb_jours} jours"))
    doublons = int(df.duplicated(["variable", "date", "lat", "lon"]).sum())
    r["Aucun doublon"] = ("ECHEC", f"{doublons} lignes en double") if doublons else ("OK", "0")

    # 2c. Points : 92, et les memes que la grille de reference 2025.
    r["92 points par message"] = (("OK", "92") if len(grille) == NB_POINTS
                                  else ("ECHEC", f"{len(grille)} points"))
    if grille_reference is not None:
        r["Memes points que 2025"] = (("OK", "coordonnees identiques")
                                      if grille == grille_reference
                                      else ("ECHEC", "coordonnees differentes"))

    # 2d. Valeurs manquantes et plages de valeurs.
    nb_nan = int(df["valeur"].isna().sum())
    r["Aucune valeur manquante"] = ("ECHEC", f"{nb_nan} manquantes") if nb_nan else ("OK", "0")
    hors = []
    for v, borne in BORNES.items():
        vals = df.loc[df["variable"] == v, "valeur"]
        if len(vals) and (vals.min() < 0 or vals.max() > borne):
            hors.append(f"{v} [{vals.min():.2f} ; {vals.max():.2f}]")
    r["Valeurs dans les bornes"] = ("ECHEC", " ; ".join(hors)) if hors else ("OK", "indices >= 0, maximums plausibles")

    # 2e. Recoupement BUI et DC avec les fichiers 12 points (si presents).
    r["Recoupement BUI/DC (12 points)"] = recouper_bui_dc(df, dossier_bui_dc)

    return r, df


def recouper_bui_dc(df, dossier):
    """Compare BUI (fbupinx) et DC (drtcode) aux fichiers 12 points, sur les jours
    et points communs. Ce sont deux extraits du meme produit : ils doivent etre egaux."""
    fichiers = sorted(Path(dossier).glob("*.grib")) if Path(dossier).exists() else []
    if not fichiers:
        return ("INFO", f"non realise : aucun fichier dans {Path(dossier).relative_to(RACINE)}")
    ref = pd.concat([lire_grib(f)[0] for f in fichiers], ignore_index=True)
    ref = ref[ref["date"].between(df["date"].min(), df["date"].max())]
    ref = ref[ref["variable"].isin(["fbupinx", "drtcode"])].drop_duplicates(["variable", "date", "lat", "lon"])
    communs = df.merge(ref, on=["variable", "date", "lat", "lon"], suffixes=("", "_ref"))
    if communs.empty:
        return ("INFO", "non realise : aucun jour commun")
    ecart = (communs["valeur"] - communs["valeur_ref"]).abs().max()
    detail = f"{len(communs)} paires, ecart max {ecart:.5f}"
    return ("OK", detail) if ecart <= TOLERANCE else ("ECHEC", detail)


# --- Etape 3 : raccord entre deux fichiers consecutifs -----------------------
def controler_raccord(df_avant, df_apres):
    """Verifie que le DC (indice cumulatif) ne fait pas de saut anormal entre le
    dernier jour d'un fichier et le premier jour du suivant.
    Regle : le saut au raccord ne depasse pas le plus grand saut d'un jour sur
    l'autre observe a l'interieur des deux fichiers."""
    dc = pd.concat([df_avant, df_apres])
    dc = dc[dc["variable"] == "drtcode"].sort_values(["lat", "lon", "date"])
    dc["saut"] = dc.groupby(["lat", "lon"])["valeur"].diff().abs()
    jour_raccord = df_apres["date"].min()
    saut_raccord = dc.loc[dc["date"] == jour_raccord, "saut"].max()
    saut_interne = dc.loc[dc["date"] != jour_raccord, "saut"].max()
    detail = f"saut au {jour_raccord} : {saut_raccord:.2f} (max interne : {saut_interne:.2f})"
    return ("OK", detail) if saut_raccord <= saut_interne else ("ECHEC", detail)


# --- Etape 4 : bilan et manifeste --------------------------------------------
def statut_global(resultats):
    return "ECHEC" if any(s == "ECHEC" for s, _ in resultats.values()) else "OK"


def empreinte_md5(chemin):
    h = hashlib.md5()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def enregistrer_dans_manifeste(chemin, debut, fin, resultats, origine, date_telechargement="",
                               nom_fichier=None):
    """Ajoute ou remplace la ligne du fichier dans le manifeste (1 ligne = 1 fichier).
    `nom_fichier` permet de garder le nom final meme quand le fichier controle est
    encore un `.part` (cas d'un echec : on garde une seule ligne par annee)."""
    chemin = Path(chemin)
    ligne = {
        "fichier": nom_fichier or chemin.name,
        "chemin": chemin.relative_to(RACINE).as_posix(),
        "debut": debut.isoformat(),
        "fin": fin.isoformat(),
        "origine": origine,
        "date_telechargement": date_telechargement,
        "taille_octets": chemin.stat().st_size if chemin.exists() else 0,
        "md5": empreinte_md5(chemin) if chemin.exists() else "",
        "date_controle": date.today().isoformat(),
        "statut": statut_global(resultats),
        "detail_echecs": " | ".join(f"{k} : {d}" for k, (s, d) in resultats.items() if s == "ECHEC"),
        "remarques": " | ".join(f"{k} : {d}" for k, (s, d) in resultats.items() if s == "INFO"),
    }
    if CHEMIN_MANIFESTE.exists():
        manifeste = pd.read_csv(CHEMIN_MANIFESTE, sep=";", dtype=str, keep_default_na=False)
        manifeste = manifeste[manifeste["fichier"] != ligne["fichier"]]
    else:
        manifeste = pd.DataFrame(columns=list(ligne))
    manifeste = pd.concat([manifeste, pd.DataFrame([ligne]).astype(str)], ignore_index=True)
    CHEMIN_MANIFESTE.parent.mkdir(parents=True, exist_ok=True)
    manifeste.sort_values("debut").to_csv(CHEMIN_MANIFESTE, sep=";", index=False, encoding="utf-8")


def afficher(nom, resultats):
    print(f"\n{nom}")
    for controle, (statut, detail) in resultats.items():
        print(f"  [{statut:5}] {controle} : {detail}")
    print(f"  => {statut_global(resultats)}")


# --- Lancement : controle des deux fichiers 2025 de reference ---------------
def main():
    grille_reference = lire_grib(FICHIER_GRILLE)[2]
    tables = []
    for nom, debut, fin in FICHIERS_2025:
        chemin = DOSSIER_2025 / nom
        resultats, df = controler_fichier(chemin, debut, fin, grille_reference)
        afficher(nom, resultats)
        enregistrer_dans_manifeste(chemin, debut, fin, resultats,
                                   origine="Requete EWDS du 20/11/2026 (exploration V0)")
        tables.append(df)

    raccord = controler_raccord(tables[0], tables[1])
    print(f"\nRaccord 30/06 -> 01/07/2025 (DC) : [{raccord[0]}] {raccord[1]}")
    print(f"\nManifeste mis a jour : {CHEMIN_MANIFESTE.relative_to(RACINE).as_posix()}")


if __name__ == "__main__":
    main()
