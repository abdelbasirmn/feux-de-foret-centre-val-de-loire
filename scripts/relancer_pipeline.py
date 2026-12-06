"""
Relance complete de la pipeline depuis un clone propre, avec journal UTF-8 (preuve ticket #20).

Le depot ne contient pas les donnees brutes (dossier data/ ignore par Git) :
le script les copie d'abord depuis le dossier indique par --brutes, puis lance
  1. scripts/pipeline_loiret_2025.py  (ticket #33, table jour x Loiret 2025)
  2. scripts/pipeline_medaillon.py    (Bronze -> Silver -> Gold, entrepot DuckDB)
et ecrit tout dans journal_relance.txt : date, SHA Git teste, versions,
commandes, sorties completes et empreintes SHA-256 des CSV produits.

Utilisation, depuis la racine du clone :
    python scripts/relancer_pipeline.py --brutes "C:/chemin/vers/brutes"
"""

import argparse
import hashlib
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
JOURNAL = RACINE / "journal_relance.txt"

# Reference de couverture BDIFF documentee dans docs/pipeline/LISEZMOI-ticket-33.md
REFERENCE_BDIFF = (
    "Export BDIFF Incendies.csv (dep. 45, type F, alertes 2015-01-01 a 2025-12-31, 135 feux) ; "
    "lignes 2025 identiques a l'extraction BDIFF du 28/11/2026 et au total du site consulte "
    "le 29/11/2026 (9 feux, 167,912 ha)"
)
COMMANDES = [
    [sys.executable, "scripts/pipeline_loiret_2025.py", "--bdiff-debut", "2025-01-01",
     "--bdiff-fin", "2025-12-31", "--bdiff-reference", REFERENCE_BDIFF],
    [sys.executable, "scripts/pipeline_medaillon.py"],
]
FICHIERS_BRUTS = ["bdiff/Incendies.csv", "météo-des-forêts/mdf_2024..csv",
                  "météo-des-forêts/mdf_2025..csv", "météo-des-forêts/mdf_2026..csv"]


def sha256(chemin):
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description="Relance la pipeline et ecrit un journal.")
    parser.add_argument("--brutes", type=Path, required=True,
                        help="Dossier des donnees brutes (contient bdiff/ et météo-des-forêts/).")
    args = parser.parse_args()

    lignes = []

    def noter(texte=""):
        print(texte)
        lignes.append(texte)

    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True,
                         text=True).stdout.strip() or "inconnu (pas un depot Git)"
    import duckdb
    import pandas
    noter("=== Relance de la pipeline depuis un clone ===")
    noter(f"Date        : {datetime.now():%Y-%m-%d %H:%M:%S}")
    noter(f"SHA teste   : {sha}")
    noter(f"Dossier     : {RACINE}")
    noter(f"Python {platform.python_version()} | pandas {pandas.__version__} | duckdb {duckdb.__version__}")

    noter("\n--- Copie des donnees brutes (non versionnees) dans data/brutes ---")
    for relatif in FICHIERS_BRUTS:
        source = args.brutes / relatif
        if not source.exists():
            sys.exit(f"Fichier brut manquant : {source}")
        cible = RACINE / "data" / "brutes" / relatif
        cible.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, cible)
        noter(f"{relatif}  SHA-256 {sha256(cible)}")

    succes = True
    for commande in COMMANDES:
        affichee = " ".join(f'"{c}"' if " " in c else c for c in ["python"] + commande[1:])
        noter(f"\n--- Commande : {affichee} ---")
        resultat = subprocess.run(commande, cwd=RACINE, capture_output=True, text=True,
                                  encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"})
        noter((resultat.stdout + resultat.stderr).rstrip())
        noter(f"Code retour : {resultat.returncode}")
        succes &= resultat.returncode == 0

    noter("\n--- CSV produits ---")
    for csv in sorted((RACINE / "resultats").glob("*.csv")):
        noter(f"resultats/{csv.name}  SHA-256 {sha256(csv)}")
    noter(f"\nBilan : {'RELANCE REUSSIE' if succes else 'ECHEC'}")

    JOURNAL.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"\nJournal ecrit : {JOURNAL.name}")
    sys.exit(0 if succes else 1)


if __name__ == "__main__":
    main()
