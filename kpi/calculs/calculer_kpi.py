"""Calcul des indicateurs et du ROI du dossier kpi/ (SDIS 45, plan annuel en 2 recommandations).

Lancer depuis la racine du dépôt :
    python kpi/calculs/calculer_kpi.py

Entrées (copiées dans kpi/calculs/entrees/, voir kpi/README.md pour leur origine) :
    gold_ifm_jour_loiret.csv  un jour par ligne, IFM moyen Copernicus du Loiret, feux BDIFF du jour
    gold_feux_loiret.csv      un feu BDIFF par ligne (163 feux, 15 saisons couvertes)
    foret_communes_45.csv     surface de forêt par commune (BD Forêt V2, table de Thanael)

Sorties : kpi/calculs/resultats/*.csv (séparateur « ; », virgule décimale).
Seule dépendance : pandas.
"""
from pathlib import Path

import pandas as pd

ICI = Path(__file__).resolve().parent
ENTREES = ICI / "entrees"
RESULTATS = ICI / "resultats"

# ---------------------------------------------------------------------------
# Paramètres (tous écrits ici, fixés avant de lire les résultats)
# ---------------------------------------------------------------------------
DEBUT_SAISON_MDF = 604        # 4 juin : premier jour publié par Météo des forêts
FIN_SAISON_MDF = 1001         # 1er octobre : dernier jour publié
SEUIL_AVANT_ETE = 11.2        # IFM, borne basse de la classe « modéré » (EFFIS)
SEUIL_ETE = 21.3              # IFM, borne basse de la classe « élevé » (≈ niveau 2 Météo des forêts)
FORET_MIN_HA = 500            # zone d'été : communes avec au moins 500 ha de forêt
GRAND_FEU_HA = 10             # « grand feu »
COUT_EQUIPE_JOUR = 300       # 1 CCF = 4 SPV x 8 h x 9,35 €/h = 299,2 €, arrondi à 300 €
EQUIPES_AVANT_ETE = 1
EQUIPES_ETE = 2
BUDGET_SDIS = 55_000_000      # budget SDIS 45 (données 2022)
VALEUR_HA_CENTRALE = 22_700   # 340,5 M€ (Cour des comptes) / 15 000 ha (Sénat) : estimé
VALEUR_HA_BASSE = 5_000       # hypothèse
SCENARIOS = [("Prudent", 0.10, VALEUR_HA_BASSE),
             ("Central", 0.25, VALEUR_HA_CENTRALE),
             ("Optimiste", 0.50, VALEUR_HA_CENTRALE)]
ANNEES_EXCEPTIONNELLES = [2009, 2011, 2017]   # les 3 printemps aux plus fortes surfaces hors saison
# Codes INSEE de communes fusionnées : code BDIFF -> code de la table forêt
FUSIONS = {"45192": "45191", "45267": "45051"}
COMMUNES_FORET_ORLEANS = ["Lorris", "Dampierre-en-Burly", "Bouzy-la-Forêt",
                          "Vitry-aux-Loges", "Chanteau"]


def lire(nom, **kw):
    return pd.read_csv(ENTREES / nom, sep=";", decimal=",", **kw)


def ecrire(df, nom):
    df.to_csv(RESULTATS / nom, sep=";", decimal=",", index=False, encoding="utf-8")
    print(f"  {nom} ({len(df)} lignes)")


def hors_saison(dates):
    md = dates.dt.month * 100 + dates.dt.day
    return (md < DEBUT_SAISON_MDF) | (md > FIN_SAISON_MDF)


def main():
    RESULTATS.mkdir(exist_ok=True)

    jours = lire("gold_ifm_jour_loiret.csv", parse_dates=["date"])
    feux = lire("gold_feux_loiret.csv", parse_dates=["date_alerte"], dtype={"code_insee": str})
    foret = lire("foret_communes_45.csv", dtype={"code_insee": str})
    foret = dict(zip(foret.code_insee, foret.foret_ha))

    # Règle de couverture : une année compte seulement si BDIFF a au moins un feu cette année-là.
    jours = jours[jours.couverture_bdiff_confirmee.astype(str) == "True"].copy()
    annees = sorted(jours.annee.unique())
    feux = feux[feux.annee.isin(annees)].copy()
    n = len(annees)

    jours["hors_saison"] = hors_saison(jours.date)
    feux["hors_saison"] = hors_saison(feux.date_alerte)
    feux["ifm"] = feux.date_alerte.map(jours.set_index("date").ifm_moyen)
    feux["foret_commune_ha"] = feux.code_insee.map(lambda c: foret.get(FUSIONS.get(c, c), 0.0))
    feux["zone_ete"] = feux.foret_commune_ha >= FORET_MIN_HA

    print(f"{len(feux)} feux, {round(feux.surface_ha.sum(), 1)} ha, {n} saisons couvertes")
    assert feux.ifm.notna().all(), "un feu n'a pas d'IFM"

    # 00 Couverture -----------------------------------------------------------
    cov = feux.groupby("annee").agg(feux=("cle_feu", "size"), hectares=("surface_ha", "sum")).reset_index()
    cov["hors_saison_feux"] = cov.annee.map(feux[feux.hors_saison].groupby("annee").size()).fillna(0).astype(int)
    cov["hors_saison_ha"] = cov.annee.map(feux[feux.hors_saison].groupby("annee").surface_ha.sum()).fillna(0).round(2)
    cov["hectares"] = cov.hectares.round(2)
    ecrire(cov, "00_couverture_par_annee.csv")

    # 01 Répartition hors saison / saison ---------------------------------------
    rows = []
    for nom, masque in [("Hors saison (avant le 4 juin, après le 1er octobre)", feux.hors_saison),
                        ("Saison Météo des forêts (4 juin - 1er octobre)", ~feux.hors_saison)]:
        x = feux[masque]
        rows.append({"periode": nom, "feux": len(x), "part_feux": round(len(x) / len(feux), 3),
                     "hectares": round(x.surface_ha.sum(), 1),
                     "part_hectares": round(x.surface_ha.sum() / feux.surface_ha.sum(), 3)})
    ecrire(pd.DataFrame(rows), "01_saisons.csv")

    # Fonctions communes aux deux recos ---------------------------------------
    def bilan(jours_an, ha_an, equipes):
        cout = jours_an * COUT_EQUIPE_JOUR * equipes
        out = {"jours_par_an": round(jours_an, 1), "equipes": equipes, "cout_par_an": round(cout),
               "part_budget_sdis": round(cout / BUDGET_SDIS, 5), "ha_couverts_par_an": round(ha_an, 2)}
        for nom, e, v in SCENARIOS:
            out[f"gain_{nom.lower()}"] = round(ha_an * e * v)
        out["bilan_central"] = round(ha_an * 0.25 * VALEUR_HA_CENTRALE - cout)
        out["point_mort_valeur_centrale"] = round(cout / (ha_an * VALEUR_HA_CENTRALE), 3) if ha_an else None
        out["point_mort_valeur_basse"] = round(cout / (ha_an * VALEUR_HA_BASSE), 3) if ha_an else None
        return out

    # 02 Reco avant l'été : sensibilité au seuil ---------------------------------
    jh, fh = jours[jours.hors_saison], feux[feux.hors_saison]
    rows = []
    for s in [5.0, 8.0, SEUIL_AVANT_ETE, 15.0, SEUIL_ETE]:
        jd, fc = jh[jh.ifm_moyen >= s], fh[fh.ifm >= s]
        r = {"seuil_ifm": s, "feux_hors_saison": len(fh), "feux_couverts": len(fc),
             "part_feux_couverts": round(len(fc) / len(fh), 3), "hectares_couverts": round(fc.surface_ha.sum(), 1),
             "part_jours_patrouille_sans_feu": round((jd.nb_feux == 0).mean(), 3),
             "proba_feu_jour_patrouille": round((jd.nb_feux > 0).mean(), 3)}
        r.update(bilan(len(jd) / n, fc.surface_ha.sum() / n, EQUIPES_AVANT_ETE))
        rows.append(r)
    ecrire(pd.DataFrame(rows), "02_avant_ete_seuils.csv")

    # 03 Reco avant l'été : variantes (2 CCF, sans les 3 printemps exceptionnels) ---
    def variante_avant_ete(nom, annees_gardees, equipes):
        j = jh[jh.annee.isin(annees_gardees)]
        f = fh[fh.annee.isin(annees_gardees)]
        jd, fc = j[j.ifm_moyen >= SEUIL_AVANT_ETE], f[f.ifm >= SEUIL_AVANT_ETE]
        k = len(annees_gardees)
        r = {"variante": nom, "saisons": k, "feux_hors_saison": len(f),
             "hectares_hors_saison": round(f.surface_ha.sum(), 1), "feux_couverts": len(fc),
             "part_feux_couverts": round(len(fc) / len(f), 3), "hectares_couverts": round(fc.surface_ha.sum(), 1),
             "proba_feu_jour_ordinaire": round((j.nb_feux > 0).mean(), 3),
             "proba_feu_jour_patrouille": round((jd.nb_feux > 0).mean(), 3)}
        r.update(bilan(len(jd) / k, fc.surface_ha.sum() / k, equipes))
        return r
    sans = [a for a in annees if a not in ANNEES_EXCEPTIONNELLES]
    ecrire(pd.DataFrame([
        variante_avant_ete("15 saisons, 1 CCF (recommandation)", annees, 1),
        variante_avant_ete("15 saisons, 2 CCF", annees, 2),
        variante_avant_ete("12 saisons sans 2009, 2011, 2017, 1 CCF", sans, 1),
    ]), "03_avant_ete_variantes.csv")

    # 04 Où : communes hors saison ---------------------------------------------
    com = (fh.groupby("commune").agg(feux=("cle_feu", "size"), hectares=("surface_ha", "sum"))
           .sort_values(["hectares", "feux"], ascending=False).reset_index())
    com["hectares"] = com.hectares.round(2)
    com["foret_orleans_5_communes"] = com.commune.isin(COMMUNES_FORET_ORLEANS)
    ecrire(com, "04_avant_ete_communes.csv")

    # 05 Reco été --------------------------------------------------------------
    je, fe = jours[~jours.hors_saison], feux[~feux.hors_saison]
    def variante_ete(nom, f, j, k):
        jd = j[j.ifm_moyen >= SEUIL_ETE]
        fc = f[(f.ifm >= SEUIL_ETE) & f.zone_ete]
        r = {"variante": nom, "saisons": k, "feux_ete": len(f), "hectares_ete": round(f.surface_ha.sum(), 1),
             "feux_dans_zone": int(f.zone_ete.sum()),
             "part_hectares_dans_zone": round(f[f.zone_ete].surface_ha.sum() / f.surface_ha.sum(), 3),
             "feux_couverts": len(fc), "part_feux_couverts": round(len(fc) / len(f), 3),
             "hectares_couverts": round(fc.surface_ha.sum(), 1),
             "part_jours_alerte_sans_feu": round((jd.nb_feux == 0).mean(), 3)}
        r.update(bilan(len(jd) / k, fc.surface_ha.sum() / k, EQUIPES_ETE))
        return r
    deux_plus_grands = fe.nlargest(2, "surface_ha").cle_feu
    p1 = [a for a in annees if a <= 2015]
    p2 = [a for a in annees if a >= 2016]
    ecrire(pd.DataFrame([
        variante_ete("15 saisons (recommandation)", fe, je, n),
        variante_ete("Sans les 2 plus grands feux (Manchecourt 2019, Vienne-en-Val 2020)",
                     fe[~fe.cle_feu.isin(deux_plus_grands)], je, n),
        variante_ete("Période de choix 2006-2015", fe[fe.annee.isin(p1)], je[je.annee.isin(p1)], len(p1)),
        variante_ete("Période de test 2016-2025", fe[fe.annee.isin(p2)], je[je.annee.isin(p2)], len(p2)),
    ]), "05_ete_variantes.csv")

    zone = pd.DataFrame([{"communes": len(foret), "communes_zone": sum(v >= FORET_MIN_HA for v in foret.values()),
                          "part_communes": round(sum(v >= FORET_MIN_HA for v in foret.values()) / len(foret), 3),
                          "part_foret": round(sum(v for v in foret.values() if v >= FORET_MIN_HA) / sum(foret.values()), 3)}])
    ecrire(zone, "06_ete_zone.csv")

    # 07 Plan annuel (les deux recos ensemble) ----------------------------------
    fc_av = fh[fh.ifm >= SEUIL_AVANT_ETE]
    fc_et = fe[(fe.ifm >= SEUIL_ETE) & fe.zone_ete]
    cout = (len(jh[jh.ifm_moyen >= SEUIL_AVANT_ETE]) / n * COUT_EQUIPE_JOUR * EQUIPES_AVANT_ETE
            + len(je[je.ifm_moyen >= SEUIL_ETE]) / n * COUT_EQUIPE_JOUR * EQUIPES_ETE)
    ecrire(pd.DataFrame([{"feux_total": len(feux), "hectares_total": round(feux.surface_ha.sum(), 1),
                          "feux_couverts": len(fc_av) + len(fc_et),
                          "hectares_couverts": round(fc_av.surface_ha.sum() + fc_et.surface_ha.sum(), 1),
                          "cout_par_an": round(cout), "part_budget_sdis": round(cout / BUDGET_SDIS, 5),
                          "grands_feux": int((feux.surface_ha >= GRAND_FEU_HA).sum()),
                          "part_ha_grands_feux": round(feux[feux.surface_ha >= GRAND_FEU_HA].surface_ha.sum()
                                                       / feux.surface_ha.sum(), 3)}]), "07_plan_annuel.csv")

    # 08 KPI : surface par feu dans le périmètre de chaque reco, par saison et en fenêtres de 3 saisons
    def kpi_par_annee(f, nom):
        g = f.groupby("annee").agg(feux=("cle_feu", "size"), hectares=("surface_ha", "sum"))
        g = g.reindex(annees, fill_value=0)
        g["hectares"] = g.hectares.round(2)
        g["surface_par_feu"] = (g.hectares / g.feux.where(g.feux > 0)).round(2)
        g["fenetre_3_saisons_feux"] = g.feux.rolling(3).sum()
        g["fenetre_3_saisons_surface_par_feu"] = (g.hectares.rolling(3).sum() / g.feux.rolling(3).sum()).round(2)
        g.insert(0, "kpi", nom)
        return g.reset_index()
    ecrire(pd.concat([
        kpi_par_annee(fc_av, "K1 surface par feu hors saison, jours IFM >= 11,2"),
        kpi_par_annee(fc_et, "K3 surface par feu d'été, zone 500 ha, jours IFM >= 21,3"),
    ]), "08_kpi_par_saison.csv")

    # 09 Groupes de comparaison internes au Loiret (pour l'attribution) -----------
    def groupe(nom, f):
        return {"groupe": nom, "feux": len(f), "hectares": round(f.surface_ha.sum(), 1),
                "surface_par_feu": round(f.surface_ha.sum() / len(f), 2)}
    ecrire(pd.DataFrame([
        groupe("K1 traité : hors saison, jours IFM >= 11,2", fc_av),
        groupe("K1 témoin : hors saison, jours IFM < 11,2", fh[fh.ifm < SEUIL_AVANT_ETE]),
        groupe("K3 traité : été, zone 500 ha, jours IFM >= 21,3", fc_et),
        groupe("K3 témoin : été, hors zone, jours IFM >= 21,3", fe[(fe.ifm >= SEUIL_ETE) & ~fe.zone_ete]),
    ]), "09_groupes_comparaison.csv")

    print("Terminé.")


if __name__ == "__main__":
    main()
