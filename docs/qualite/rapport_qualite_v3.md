# Profilage et Rapport de Qualité — Région Centre-Val de Loire (Loiret - 45)

## 1. Profilage chiffré des sources

### Source 1 : BDIFF (*Base de Données des Incendies de Forêt en France*) — Historique des incendies de forêt (*Incendies_france entiere_2006-2015.csv* & *2016-2025.csv*, Loiret 45)
* **Volume et période :** On recense *163* incendies dans le Loiret entre le *2006-06-10* et le *2025-07-18* (répartis sur *137* jours distincts avec feu, dont *20* jours multi-feux regroupant *46* feux ; pour *883* incendies en Centre-Val de Loire du *2006-06-10* au *2025-10-23*, et *52 811* sur la France entière du *2006-01-01* au *2025-12-31*).
* **Localisation, unicité et clés :** Les feux sont localisés à l'échelle de la commune (*Code INSEE* — *Institut national de la statistique et des études économiques* — et *Nom de la commune*). Le fichier ne contient aucun doublon sur la clé *(Année, Numéro, dep — département)* (*0* doublon constaté sur les trois périmètres) et couvre *90* communes distinctes du Loiret (*468* en Centre-Val de Loire et *9 675* en France entière), toutes reconnues sans erreur dans la liste officielle de l'INSEE.
* **Taux de remplissage :**
  * **Champs complets à 100 % :** Toutes les informations indispensables à notre analyse sont présentes (*Année*, *Numéro*, *Département*, *Code INSEE*, *Nom de la commune*, *Date de première alerte*, *Surface parcourue (m2)* comprise entre *5 m²* et *2 500 000 m²*, *Surface forêt (m2)* comprise entre *0* et *1 200 000 m²*, et *Précision des surfaces*).
  * **Champs incomplets ou vides :** La cause du départ de feu (*Nature*) n'est renseignée que dans *17,04 %* des cas (*112* lignes vides sur l'extrait initial), et la mention *Décès ou bâtiments touchés* dans *11,85 %* des cas (*119* lignes vides). Les colonnes *Surface maquis garrigues (m2)* et *Type de peuplement* sont quant à elles entièrement vides (*0 %*). Entre 2006 et 2025, les années 2007, 2008, 2012, 2013 et 2024 ne sont pas incluses dans la base car sans feu.

### Source 2 : Copernicus CEMS (*Copernicus Emergency Management Service*) — Indice FWI (*Fire Weather Index*, fichiers GRIB *2006–2015* et *2016–2025*, Loiret 45)
* **Volume, résolution et période :** Après fusion des deux archives décennales GRIB sur le département du Loiret (*45*), la base totalise *146 100* observations (*7 305* jours × *20* points de grille), couvrant sans interruption les *20* années du *2006-01-01* au *2025-12-31* (soit *365* jours pour les années standard et *366* jours pour les années bissextiles *2008, 2012, 2016, 2020, 2024*).
* **Emprise géographique et grille :** Les *20* points de grille couvrent l'emprise du Loiret entre *47.35°* et *48.20°* de latitude Nord et *1.60°* à *3.20°* de longitude Est (résolution `0,25°`). Chaque commune du référentiel géographique (`bdtopo_hydro_45.gpkg`) est rattachée 1-à-1 à sa maille Copernicus la plus proche via son **centroïde forestier** (`BD Forêt® V2` ∩ `communes_45`, ou centroïde communal en l'absence de forêt), permettant de localiser l'indice météo (`fwi_maille`) à l'échelle du massif communal tout en conservant les agrégats départementaux (`fwi_mean`, `fwi_max` et moyennes glissantes `7 j` / `14 j`).
* **Complétude, unicité et bornes physiques :** *0* jour manquant sur les *7 305* attendus, *0* valeur manquante (*0,00 %* de *NaN*), *0* doublon spatio-temporel sur *(date, latitude, longitude)* et *0* valeur physiquement aberrante (*FWI < 0*).
* **Distribution statistique (2006–2025) :** Sur les *20* ans, l'indice FWI varie de *0.00* à *67.84* (pic maximal atteint en *2015*, suivi de *64.35* en *2022* et *64.27* en *2019*), avec une médiane à *1.52* et une moyenne globale à *5.99* (les moyennes annuelles les plus élevées étant observées en *2019* à *9.09*, *2020* à *9.00* et *2018* à *8.59*, contre *2.81* en *2024*).

### Source 3 : Météo des forêts — Prévision départementale (*mdf_2024.csv* à *mdf_2026.csv*, cadrage comparatif 2024–2026)
* **Rôle dans l'architecture :** Déployée uniquement depuis juin 2024 sur les saisons estivales, cette source sert exclusivement de **référentiel de comparaison récent** (Loiret *45* vs Centre-Val de Loire vs France entière) et de repère opérationnel sur les étés récents.
* **Volume et période :** L'ensemble regroupe *35 616* lignes sur la France entière (*96* départements), couvrant *371* journées de publication du *2024-06-03* au *2026-10-05* (*120* bulletins en 2024, *120* en 2025 et *131* en 2026 pour le Loiret, soit *720*, *720* et *786* bulletins sur les *6* départements du Centre-Val de Loire), pour une validité **J1** (*lendemain de publication*) du *2024-06-04* au *2026-10-06*.
* **Anomalies corrigées à l'ingestion :** Harmonisation des noms de colonnes (*nom_dep* en 2024/2026 vs *dep_nom* en 2025), remise au format sur 2 chiffres du code département *num_dep* (*105* codes bruts ramenés à *96* départements) et alignement impératif sur la **date de validité J1/J2** (*100 %* de valeurs valides entre *1* Faible et *4* Très élevé).

### Source 4 : Données climatologiques — Relevés journaliers Météo-France (*Q_45_* : *RR-T-Vent* & *autres-paramètres*, Loiret 45)
* **Volume et période :** Après fusion des archives *RR-T-Vent* (*pluie — RR, températures — TN/TM/TX, vent moyen — FFM*) et *autres-paramètres* (*humidité relative — UN/UM*) sur le Loiret (*45*), on compte *855 114* lignes (*1 ligne = 1 station × 1 jour*) réparties sur *70* stations (*NUM_POSTE*), du *1950-01-01* au *2026-11-18* (*7 557* lignes sur *11* stations actives pour *2025–2026* et *847 557* lignes sur *70* stations pour *1950–2024*).
* **Unicité, bornes et cohérence :** *0* ligne hors Loiret (*45*), *0* date invalide, *0* doublon sur *(NUM_POSTE, AAAAMMJJ)*, *0* valeur hors bornes physiques et *0* inversion thermique (*TN > TX*).
* **Disponibilité des variables et continuité :** Si la pluie (*RR*) est disponible à *100,0 %* et la température maximale (*TX*) à *39,9 %*, le vent (*FFM*) et l'humidité (*UN*, *UM*) ne couvrent que *5,1 %* des lignes totales (concentrés sur *3* stations complètes : *Amilly*, *Orléans* et *Villemurlin*), et *32* stations sur *70* présentent des trous calendaires (*78* coupures au total). Ces relevés locaux viennent compléter l'indice FWI pour vérifier les précipitations locales (*RR*) et les paramètres stations au sol.

### Source 5 : Données géographiques, BD TOPO & BD Forêt — WFS Géoplateforme (*EPSG:2154* — *Lambert-93*) & fichiers locaux (Loiret 45)
* **Filtrage strict sur le Loiret (45) :** Après isolement du polygone du département *45*, le socle géographique retenu compte *287* communes (sur *847* de l'emprise rectangulaire *BBOX_LOIRET* et face aux *325* communes du fichier *Admin_forêt_donnees_carte_loiret.xlsx*), *74* casernes (sur *186*), *1 494* plans d'eau, *1 236* cours d'eau, *1 535* détails hydrographiques et *21 119* polygones forêt (*97,6 %* d'appariement attributaire sur *ID* avec *BDFORET_données.csv*), complétés par les *1 866* carreaux DFCI (*Défense des Forêts Contre les Incendies*, maille *2 × 2 km*) du Loiret.
* **Intégrité géométrique et export :** Toutes les couches sont projetées en *EPSG:2154* avec *0* géométrie vide et *0* géométrie invalide après réparation via *make_valid* (*198* polygones forêt corrigés sur l'extraction initiale), et enregistrées dans *data/clean/bdtopo_hydro_45.gpkg*.

---

## 2. Croisement central : Copernicus CEMS (FWI) × BDIFF (Loiret, 2006–2025)

* **Choix de la méthode de jointure (rattachement spatial `centroide_forestier` + agrégation `date`) :** BDIFF localisant chaque incendie à la commune (`Code INSEE`) sans point GPS exact, chaque commune est rattachée 1-à-1 à la plus proche des `20` mailles Copernicus (`0,25°`) via son **centroïde forestier** (`BD Forêt® V2` ∩ `communes_45`) pour extraire l'indice localisé **`fwi_maille`** sans duplication de ligne. Sur les *163* feux du Loiret, **`149` feux (`91,4 %`)** sont rattachés par `centroide_forestier` sur **`11` mailles Copernicus distinctes sur `20`** (avec un écart absolu moyen de **`2,17` points** entre `fwi_maille` et la moyenne départementale `fwi_mean`), et **`14` feux (`8,6 %`)** bénéficient d'un **`repli_departemental`** (`fwi_mean`) car leurs communes (ex. *Manchecourt*, *Triguères*) sont absentes de l'extraction WFS partielle (`287` communes sur `325`). En parallèle, l'agrégation départementale par `date` (`fwi_mean`, `fwi_max`, moyennes glissantes `fwi_mean_7j` et `fwi_mean_14j`) caractérise l'ensemble des `7 305` jours calendaires.

### Intégrité de la jointure spatio-temporelle (2006–2025)
* **Appariement intégral sur 20 ans :** Contrairement à *Météo des forêts* (qui ne couvre que *9* feux sur *163*, soit *5,52 %*), le croisement entre *BDIFF* et *Copernicus CEMS (FWI)* sur l'ensemble de la période *2006–2025* affiche un taux d'appariement de **100 % (*163 / 163* incendies, *0* *NaN*)** et conserve exactement le grain initial sans aucune duplication de ligne.
* **Discrimination nette entre jours sans feu et jours avec feu :** Sur les *7 305* jours de la période *2006–2025* dans le Loiret (*7 168* jours sans feu vs *137* jours distincts avec feu), l'indice FWI est **plus de 4 fois supérieur en moyenne** (et près de **15 fois supérieur en médiane**) les jours d'incendie :

| Régime journalier (Loiret, 2006–2025) | Nombre de jours | FWI moyen départemental | FWI médian départemental | FWI max spatial moyen | FWI moyen glissant (7 jours) |
|---|---|---|---|---|---|
| **Jours SANS feu** | 7 168 | 5,65 | 1,67 | 8,72 | 5,73 |
| **Jours AVEC feu** | 137 | 23,96 | 24,53 | 31,06 | 19,93 |

### Répartition des incendies et surfaces brûlées selon les classes de danger FWI (`fwi_maille` vs `fwi_max` départemental)
* **Comparaison localisée (`fwi_maille`) vs pic départemental (`fwi_max`) :** Sur les *163* incendies recensés dans le Loiret entre *2006* et *2025* (pour un total de *1 229,16 ha* parcourus), le passage de `fwi_max` départemental à l'indice localisé à la maille forestière (`fwi_maille`) affine l'exposition réelle des secteurs touchés : **`102` feux (`62,58 %`)** et **`1 048,02 ha` (`85,26 %` des surfaces brûlées)** surviennent dès le seuil *Élevé* (`fwi_maille >= 21.3`), contre **`126` feux (`77,30 %`)** et **`1 112,20 ha` (`90,48 %`)** en `fwi_max` départemental :

| Classe de danger FWI | Feux (`fwi_maille`) | Surface (`fwi_maille`, ha) | Part surfaces (`fwi_maille`) | Feux (`fwi_max` dép.) | Surface (`fwi_max` dép., ha) |
|---|---|---|---|---|---|
| **1 - Très faible** (*< 5.2*) | 8 | 35,76 | 2,91 % | 2 | 0,06 |
| **2 - Faible** (*5.2 – 11.2*) | 15 | 37,26 | 3,03 % | 13 | 64,20 |
| **3 - Modéré** (*11.2 – 21.3*) | 38 | 108,12 | 8,80 % | 22 | 52,70 |
| **4 - Élevé** (*21.3 – 38.0*) | 76 | 303,57 | 24,70 % | 72 | 260,98 |
| **5 - Très élevé** (*38.0 – 50.0*) | 17 | 329,80 | 26,83 % | 32 | 371,34 |
| **6 - Extrême** (*>= 50.0*) | 9 | 414,65 | 33,73 % | 22 | 479,88 |
| **Total (Loiret, 2006–2025)** | **163** | **1 229,16** | **100,00 %** | **163** | **1 229,16** |

*(Note d'audit : la localisation par centroïde forestier différencie nettement les communes lors d'un même épisode multi-feux. Par exemple, le 11 août 2022 [moyenne départementale `51,95`, max `64,35`], `fwi_maille` atteint `64,35` à Cléry-Saint-André [1,5 ha], `55,66` à Mézières-lez-Cléry [5 ha] et Loury [0,05 ha], `51,96` à Bouzy-la-Forêt [40 ha] et Châteauneuf-sur-Loire [0,6 ha], et `50,51` à Sainte-Geneviève-des-Bois [6 ha]. Les feux de juillet 2019 atteignent `64,27` à Pressigny-les-Pins [111 ha] et `58,86` en repli départemental à Manchecourt [250 ha]).*

### Cadrage comparatif avec *Météo des forêts* et la climatologie locale
* **Comparaison récente (2024–2025) avec *Météo des forêts* :** Sur la période commune *2024–2025* (*9* feux dans le Loiret, tous survenus entre le *24 juin* et le *18 juillet 2025* sur *6* jours calendaires, *0* feu en 2024 et *0* feu après le *18 juillet 2025*), les *9* incendies sont appariés à *100 %* en validité **J1** et **J2** (*8* feux en niveau *2 — Modéré* et *1* feu en niveau *3 — Élevé*, avec *114* jours sans feu sur les *120* jours de la campagne estivale *04/06/2025 → 01/10/2025*).
* **Apport des stations Météo-France au sol :** Les *3* stations complètes (*Amilly*, *Orléans*, *Villemurlin*) couvrent *137/137* jours de feu BDIFF et montrent qu'aucun incendie ne se déclenche lorsqu'il pleut plus de *5 mm* sur l'ensemble du département (*rr_min_dep > 5.0* : *0* cas), bien que des averses orageuses localisées (*rr_max_dep > 5.0*) soient relevées dans *18* cas sur une partie du département.

---

## 3. Règles de qualité retenues

| N° | Dimension | Ce que l'on contrôle | Règle à respecter | Seuil d'alerte (et justification) | Action en cas d'erreur |
|---|---|---|---|---|---|
| **RQ-01** | Validité géographique | *Code INSEE* dans *BDIFF* et emprise spatiale de la grille *Copernicus FWI* | Code INSEE valide sur 5 chiffres dans le *45* (*90* communes) ; grille FWI bornée sur le Loiret (*20* points de grille). | *> 0 %* d'erreur ou point hors emprise (*0 %* constaté). | **Bloquer** le chargement et écarter la ligne en rejet. |
| **RQ-02** | Complétude et unicité spatio-temporelle (*FWI* & *BDIFF*) | Clé *(Année, Numéro, dep)* dans *BDIFF*, clé *(date, latitude, longitude)* dans *FWI* et taux d'appariement *FWI × BDIFF* | *0* doublon, *0* jour manquant sur *2006–2025* (*7 305* jours), *0* *NaN*, *100 %* d'appariement *FWI × BDIFF* (*163/163*) et traçabilité du type de rattachement (`149` centroïdes forestiers + `14` replis). | *> 0* doublon, *> 0* jour manquant ou perte de grain à la jointure. | **Bloquer** la fusion ou le croisement en cas de rupture de série ou de grain. |
| **RQ-03** | Vraisemblance physique | *Surface parcourue (m2)* dans *BDIFF* et valeurs *FWI* | Surface *> 0* et *< 50 000 000 m²* ; indice *FWI >= 0* (*0* valeur négative, plage observée *0.00* à *67.84*). | *> 0* valeur *FWI < 0* ou *> 1 %* de surfaces aberrantes. | **Alerter** et isoler les lignes suspectes pour vérification. |
| **RQ-04** | Cohérence des référentiels comparatifs (*MDF* & *Stations*) | Normalisation *num_dep* (2 chiffres) et validité *J1/J2* dans *Météo des forêts* ; bornes physiques et codes qualité *Q...* des stations | *0* doublon *(num_dep, date)*, notes dans *{1..4}*, *0* inversion *TN > TX* et traçabilité des codes qualité (*9.0*) et trous stations (*78* coupures). | *> 0* doublon/note invalide ou *> 20 %* de données non validées sur une variable station. | **Alerter** et cantonner *MDF* au cadrage comparatif *2024–2026*. |
| **RQ-05** | Conformité spatiale et géométrique (*EPSG:2154*) | CRS, géométries vides/invalides, périmètre *45* et jointure *ID* forêt | CRS *EPSG:2154*, *0* géométrie vide, réparation via *make_valid* et conservation du grain forêt (*21 119* polygones). | *> 0* géométrie vide ou invalide non réparée. | **Réparer / filtrer** et documenter les écarts de périmètre (*287* vs *325* communes). |

---

## 4. Bilan : ce que ces données permettent d'affirmer (et leurs limites)

* **Ce que nous pouvons affirmer avec certitude :**
  * **Une couverture historique continue et sans lacune sur 20 ans (2006–2025) :** Le couplage **Copernicus CEMS (FWI) × BDIFF** permet d'analyser l'intégralité des *163* incendies du Loiret (*137* jours distincts) sans perte de données (*100 %* d'appariement, *0* jour manquant sur *7 305* jours), comblant ainsi le vide historique de *Météo des forêts* avant *2024*.
  * **Une forte pertinence discriminante de l'indice FWI sur le Loiret :** Les jours d'incendie affichent un FWI moyen de *23,96* (contre *5,65* les jours sans feu) et un FWI glissant sur 7 jours de *19,93* (contre *5,73*), et *85,26 %* des surfaces brûlées sur 20 ans (`1 048,02 ha` sur `1 229,16 ha`) se concentrent lorsque l'indice localisé `fwi_maille` dépasse *21,3* (classes *Élevé*, *Très élevé* et *Extrême*).
  * **Un socle géographique et comparatif solide :** Les couches vectorielles du Loiret (*bdtopo_hydro_45.gpkg* en *EPSG:2154*), les stations Météo-France de référence (*Amilly*, *Orléans*, *Villemurlin*) et les bulletins *Météo des forêts* (*2024–2026*) permettent de contextualiser les feux par commune, massif forestier et carreau DFCI, mais aussi de comparer le Loiret au Centre-Val de Loire et à la France entière sur *2025*.

* **Ce que ces données ne permettent pas de dire :**
  * **La finesse intra-communale ou parcellaire du danger météo :** Avec *20* points de grille (`0,25°`, soit ~25 × 25 km) sur le Loiret, le rattachement par centroïde forestier (`fwi_maille`, écart moyen de `2,17` points face à `fwi_mean`) distingue les grandes zones du département (*11* mailles touchées sur *20*), mais reste une approximation à l'échelle du massif communal : il ne mesure pas le micro-climat d'un carreau DFCI précis (`2 × 2 km`), et *14* feux (`8,6 %`) reposent sur un repli départemental faute de polygone WFS sur ces communes.
  * **Les seuils opérationnels français officiels :** Les classes de danger FWI (*Très faible* à *Extrême*) suivent la nomenclature européenne CEMS/EFFIS et ne correspondent pas directement aux niveaux d'alerte départementaux (*1* à *4*) de *Météo des forêts*.
  * **L'origine humaine ou accidentelle des départs de feu :** La cause (*Nature*) restant absente dans *82,96 %* des fiches BDIFF du Loiret, l'indice FWI évalue dans quelle mesure les conditions météo favorisent le départ et la propagation d'un feu, mais ne permet pas d'expliquer le facteur déclencheur initial.

---

## 5. Fichiers utilisés et étapes pour relancer les notebooks

* **Fichiers sources utilisés :**
  * **Incendies (BDIFF) — dossier *data\brutes\bdiff* :** *Incendies_france entiere_2006-2015.csv* et *Incendies_france entiere_2016-2025.csv* (*163* feux retenus sur le Loiret *45*).
  * **Indice danger incendie historique (Copernicus CEMS FWI) — dossier *data\brutes\copernicus cems_ FWI* :** 2 fichiers GRIB couvrant *2006–2015* et *2016–2025* sur le Loiret (*146 100* observations sur *7 305* jours et *20* points de grille).
  * **Prévisions (Météo des forêts, cadrage comparatif) — dossier *data\brutes\météo-des-forêts* :** *mdf_2024.csv* (*120* bulletins / dép.), *mdf_2025.csv* (*120* bulletins / dép.) et *mdf_2026.csv* (*131* bulletins / dép.).
  * **Climatologie Météo-France — dossier *data\brutes\données climatologiques* :** *Q_45_latest-2025-2026_autres-parametres.csv.gz*, *Q_45_latest-2025-2026_RR-T-Vent.csv.gz*, *Q_45_previous-1950-2024_autres-parametres.csv.gz* et *Q_45_previous-1950-2024_RR-T-Vent.csv.gz* (*855 114* lignes sur *70* stations du *1950-01-01* au *2026-11-18*).
  * **Données géographiques — dossiers *admin_express*, *carroyage_2km_DFCI* et *BD_forets* :** *Admin_forêt_donnees_carte_loiret.xlsx*, *carroyage_dfci_loiret.xlsx* et *BDFORET_données.csv*, complétés par les flux WFS Géoplateforme (*EPSG:2154*) et exportés vers *data\clean\bdtopo_hydro_45.gpkg*.
  * **Fichiers nettoyés exportés — dossier *data\clean* :** *bdiff_45_clean.csv*, *mdf_45_clean.csv* et *bdtopo_hydro_45.gpkg*.
  * **Sources écartées (tracées pour conformité) :** *copernicus-bui-dc* (3 fichiers *.grib* partiels 2025 — remplacés par la série complète *Copernicus CEMS FWI 2006–2025*) et *OCS_GE* (*DIFF_D045_2023_2020* — limité à l'évolution *2020–2023*).

  [Accès au dossier partagé des données](https://oxymis-my.sharepoint.com/:f:/r/personal/t_barthelemy_hetic_eu/Documents/data?d=wd6f969ce93764799b1b7f560204f6171&csf=1&web=1&e=hTJOs0)

---

* **Étapes pour relancer les notebooks (*scripts_audit_qualite_et_cles.ipynb*, *audit_qualite_FWI_copernicus.ipynb*, *scripts_audit_qualite_donnees_climato.ipynb*, *scripts_audit_qualite_autres_sources.ipynb*) :**
  1. Vérifier que l'environnement Python dispose des bibliothèques *pandas*, *numpy*, *xarray*, *cfgrib* (avec *eccodes*), *geopandas* et *shapely*.
  2. Vérifier que les chemins locaux pointent vers les répertoires *data\brutes* et *data\clean* (en veillant à l'absence d'erreur d'encodage de chemin sous Windows pour *eccodes*).
  3. Exécuter séquentiellement les cellules de chargement, de contrôle qualité et de croisement spatial.