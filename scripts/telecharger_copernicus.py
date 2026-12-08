"""
Ticket #14 - Telechargement de l'historique Copernicus (CEMS, FWI) depuis EWDS.

But : recuperer, annee par annee, les 7 indices du systeme FWI sur l'emprise
regionale, avec EXACTEMENT les memes parametres que la requete d'origine de 2025,
puis controler chaque fichier avant de l'accepter.

Utilisation (depuis la racine du depot) :
  python scripts/telecharger_copernicus.py 2024              -> une annee (pilote)
  python scripts/telecharger_copernicus.py 2006 2024         -> de 2006 a 2024
  python scripts/telecharger_copernicus.py 2024 --simulation -> affiche la requete, ne telecharge rien

Cle API : elle n'est JAMAIS dans ce script. La bibliotheque cdsapi la lit elle-meme
dans le fichier personnel .cdsapirc (dossier utilisateur de chaque membre, hors depot).

Sorties :
  - data/brutes/copernicus/cems-fire-hist_v4-1_cvl_7idx_AAAA.grib  (donnees, non commitees)
  - docs/sources/manifeste_copernicus.csv                           (une ligne par fichier)

Dependances : cdsapi, eccodes, numpy, pandas.
"""

import argparse
import sys
import time
from datetime import date, datetime
from pathlib import Path

import controler_copernicus as cc   # module de controle, dans le meme dossier

# --- Parametres -------------------------------------------------------------
DOSSIER_SORTIE = cc.RACINE / "data" / "brutes" / "copernicus"
GABARIT_NOM = "cems-fire-hist_v4-1_cvl_7idx_{annee}.grib"

# Requete d'origine du 20/11/2026 (page "Your requests" d'EWDS), seule l'annee change.
DATASET = "cems-fire-historical-v1"
REQUETE_BASE = {
    "product_type": "reanalysis",
    "variable": [                                   # les 7 indices FWI
        "build_up_index", "drought_code", "duff_moisture_code", "fine_fuel_moisture_code",
        "fire_daily_severity_rating", "fire_weather_index", "initial_fire_spread_index",
    ],
    "dataset_type": "consolidated_dataset",
    "system_version": ["4_1"],
    "month": [f"{m:02d}" for m in range(1, 13)],
    "day": [f"{j:02d}" for j in range(1, 32)],     # jours inexistants ignores par EWDS
    "grid": "original_grid",
    "data_format": "grib",
    "area": [49, 0, 46, 3.5],                       # [N, O, S, E], emprise regionale
}
ATTENTES_ENTRE_ESSAIS = [60, 300, 900]   # secondes : 1 min, 5 min, 15 min


# --- Etape 1 : verifier la configuration, sans jamais lire ni afficher la cle --
def verifier_configuration():
    """Arrete le script AVANT toute requete si le fichier .cdsapirc manque.
    On ne lit que la ligne 'url' pour verifier qu'elle pointe vers EWDS."""
    fichier = Path.home() / ".cdsapirc"
    if not fichier.exists():
        sys.exit("Fichier .cdsapirc introuvable dans ton dossier utilisateur.\n"
                 "Cree-le avec ton URL EWDS et ta cle personnelle (voir la page "
                 "'Your profile' d'EWDS). Ne le mets jamais dans le depot.")
    lignes_url = [l for l in fichier.read_text(encoding="utf-8").splitlines()
                  if l.strip().startswith("url")]
    if not lignes_url or "ewds.climate.copernicus.eu" not in lignes_url[0]:
        sys.exit("Le fichier .cdsapirc ne pointe pas vers EWDS "
                 "(url attendue : https://ewds.climate.copernicus.eu/api).")
    print("Configuration EWDS trouvee (.cdsapirc, hors depot).")


# --- Etape 2 : savoir si une annee est deja faite ----------------------------
def deja_valide(chemin):
    """Vrai si le fichier final existe ET si le manifeste le note OK avec la meme
    empreinte MD5. Sinon (absent, echec, fichier modifie), on le refait."""
    if not chemin.exists() or not cc.CHEMIN_MANIFESTE.exists():
        return False
    manifeste = cc.pd.read_csv(cc.CHEMIN_MANIFESTE, sep=";", dtype=str, keep_default_na=False)
    ligne = manifeste[manifeste["fichier"] == chemin.name]
    return (len(ligne) == 1 and ligne["statut"].iloc[0] == "OK"
            and ligne["md5"].iloc[0] == cc.empreinte_md5(chemin))


# --- Etape 3 : telecharger une annee, avec plusieurs essais ------------------
def telecharger(annee, chemin_part):
    import cdsapi                      # importe ici : la simulation n'en a pas besoin
    requete = {**REQUETE_BASE, "year": [str(annee)]}
    client = cdsapi.Client()           # lit url et cle dans .cdsapirc, sans les afficher
    for essai, attente in enumerate([0] + ATTENTES_ENTRE_ESSAIS, start=1):
        if attente:
            print(f"  Nouvel essai dans {attente // 60} min...")
            time.sleep(attente)
        try:
            client.retrieve(DATASET, requete).download(str(chemin_part))
            return True, ""
        except Exception as e:         # reseau coupe, serveur occupe, requete refusee...
            # On n'affiche que le type et le message d'erreur, jamais la configuration.
            erreur = f"{type(e).__name__} : {str(e)[:300]}"
            print(f"  Essai {essai} echoue -> {erreur}")
    return False, erreur


# --- Etape 4 : controler le raccord avec les annees voisines -----------------
def fichier_voisin(annee):
    """Fichier deja valide de l'annee donnee, s'il existe (2025 : fichiers de reference)."""
    if annee == 2025:
        return {"debut": cc.DOSSIER_2025 / cc.FICHIERS_2025[0][0],
                "fin": cc.DOSSIER_2025 / cc.FICHIERS_2025[1][0]}
    chemin = DOSSIER_SORTIE / GABARIT_NOM.format(annee=annee)
    return {"debut": chemin, "fin": chemin} if deja_valide(chemin) else None


def controler_raccords(annee, df):
    resultats = {}
    avant, apres = fichier_voisin(annee - 1), fichier_voisin(annee + 1)
    if avant:
        resultats[f"Raccord DC {annee - 1} -> {annee}"] = cc.controler_raccord(cc.lire_grib(avant["fin"])[0], df)
    if apres:
        resultats[f"Raccord DC {annee} -> {annee + 1}"] = cc.controler_raccord(df, cc.lire_grib(apres["debut"])[0])
    if not resultats:
        resultats["Raccord DC"] = ("INFO", "aucune annee voisine encore disponible")
    return resultats


# --- Etape 5 : traiter une annee de bout en bout -----------------------------
def traiter_annee(annee, grille_reference):
    nom = GABARIT_NOM.format(annee=annee)
    chemin = DOSSIER_SORTIE / nom
    chemin_part = chemin.with_name(nom + ".part")    # fichier provisoire
    debut, fin = date(annee, 1, 1), date(annee, 12, 31)
    print(f"\n=== {annee} : {nom}")

    if deja_valide(chemin):
        print("  Deja telecharge et valide : on passe.")
        return "OK"

    DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)
    moment = datetime.now().strftime("%Y-%m-%d %H:%M")
    ok, erreur = telecharger(annee, chemin_part)
    if not ok:
        resultats = {"Telechargement": ("ECHEC", erreur)}
        cc.enregistrer_dans_manifeste(chemin_part, debut, fin, resultats, origine="EWDS",
                                      date_telechargement=moment, nom_fichier=nom)
        print("  => ECHEC du telechargement, note dans le manifeste.")
        return "ECHEC"

    resultats, df = cc.controler_fichier(chemin_part, debut, fin, grille_reference)
    if df is not None:
        resultats.update(controler_raccords(annee, df))
    cc.afficher(chemin_part.name, resultats)

    statut = cc.statut_global(resultats)
    if statut == "OK":
        chemin_part.replace(chemin)                  # le fichier devient definitif
        cc.enregistrer_dans_manifeste(chemin, debut, fin, resultats, origine="EWDS",
                                      date_telechargement=moment)
    else:                                            # on garde le .part pour l'examiner
        cc.enregistrer_dans_manifeste(chemin_part, debut, fin, resultats, origine="EWDS",
                                      date_telechargement=moment, nom_fichier=nom)
        print(f"  Fichier garde pour examen : {chemin_part.relative_to(cc.RACINE).as_posix()}")
    return statut


def main():
    parser = argparse.ArgumentParser(description="Telecharge l'historique Copernicus FWI annee par annee.")
    parser.add_argument("debut", type=int, help="premiere annee (ex. 2024)")
    parser.add_argument("fin", type=int, nargs="?", help="derniere annee (par defaut = debut)")
    parser.add_argument("--simulation", action="store_true",
                        help="affiche les requetes sans rien telecharger")
    args = parser.parse_args()
    annees = list(range(args.debut, (args.fin or args.debut) + 1))
    # On commence par l'annee la plus recente : elle se raccorde directement a 2025.
    annees.sort(reverse=True)

    if args.simulation:
        for annee in annees:
            print(f"{annee} -> {DOSSIER_SORTIE.relative_to(cc.RACINE).as_posix()}/{GABARIT_NOM.format(annee=annee)}")
            print(f"  {DATASET} {dict(REQUETE_BASE, year=[str(annee)])}")
        return

    verifier_configuration()
    grille_reference = cc.lire_grib(cc.FICHIER_GRILLE)[2]
    bilan = {annee: traiter_annee(annee, grille_reference) for annee in annees}

    print("\nBilan :", ", ".join(f"{a} {s}" for a, s in sorted(bilan.items())))
    print(f"Manifeste : {cc.CHEMIN_MANIFESTE.relative_to(cc.RACINE).as_posix()}")


if __name__ == "__main__":
    main()
