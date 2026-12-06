# Profilage et Rapport de Qualité — Région Centre-Val de Loire (Loiret - 45)

## 1. Profilage chiffré des sources communes

### Source 1 : BDIFF (*Base de Données des Incendies de Forêt en France*) — Historique des incendies de forêt (*Incendies_france entiere_2006-2015.csv* & *2016-2025.csv*, Loiret 45)
* **Volume et période :** On recense *163* incendies dans le Loiret entre le *2006-06-10* et le *2025-07-18* (pour *883* incendies en Centre-Val de Loire du *2006-06-10* au *2025-10-23*, et *52 811* sur la France entière du *2006-01-01* au *2025-12-31*).
* **Localisation, unicité et clés :** Les feux sont localisés à l'échelle de la commune (*Code INSEE* — *Institut national de la statistique et des études économiques* — et *Nom de la commune*). Le fichier ne contient aucun doublon sur la clé *(Année, Numéro, dep — département)* (*0* doublon constaté sur les trois périmètres) et couvre *90* communes distinctes du Loiret (*468* en Centre-Val de Loire et *9 675* en France entière), toutes reconnues sans erreur dans la liste officielle de l'INSEE.
* **Taux de remplissage :**
  * **Champs complets à 100 % :** Toutes les informations indispensables à notre analyse sont présentes (*Année*, *Numéro*, *Département*, *Code INSEE*, *Nom de la commune*, *Date de première alerte*, *Surface parcourue (m2)* comprise entre *5 m²* et *2 500 000 m²*, *Surface forêt (m2)* comprise entre *0* et *1 200 000 m²*, et *Précision des surfaces*).
  * **Champs incomplets ou vides :** La cause du départ de feu (*Nature*) n'est renseignée que dans *17,04 %* des cas (*112* lignes vides sur l'extrait initial), et la mention *Décès ou bâtiments touchés* dans *11,85 %* des cas (*119* lignes vides). Les colonnes *Surface maquis garrigues (m2)* et *Type de peuplement* sont quant à elles entièrement vides (*0 %*).[cite: 12]

### Source 2 : Météo des forêts — Prévision départementale (*mdf_2024.csv* à *mdf_2026.csv*)
* **Volume et période :** L'ensemble regroupe *35 616* lignes sur la France entière (*96* départements), couvrant *371* journées de publication du *2024-06-03* au *2026-10-05* (uniquement durant la saison d'été, de juin à octobre : *120* bulletins en 2024, *120* en 2025 et *131* en 2026 pour le Loiret, soit *720*, *720* et *786* bulletins sur les *6* départements du Centre-Val de Loire), pour une validité **J1** (*lendemain de publication*) du *2024-06-04* au *2026-10-06*.
* **Anomalies repérées lors de l'audit :**
  * **Changement de nom de colonne :** D'une année sur l'autre, le nom du département change de colonne : il apparaît sous *nom_dep* (*nom du département*) dans deux fichiers (2024, 2026 .csv) (*67,65 %* des lignes) et sous *dep_nom* (*département nom*) dans le troisième (2025 .csv) (*32,35 %* des lignes).
  * **Format du numéro de département :** La colonne *num_dep* (*numéro de département*) affiche *105* codes différents pour *96* départements réels, car le zéro initial devant les départements *1* à *9* a sauté dans l'un des fichiers.
  * **Niveaux de danger :** Les indicateurs *niveau_j1* (*niveau de danger prévu pour le lendemain*) et *niveau_j2* (*niveau de danger prévu pour le surlendemain*) sont complets à *100 %* et respectent tous l'échelle officielle allant de *1* (Faible) à *4* (Très élevé).

### Source 3 : Données climatologiques — Relevés journaliers Météo-France (*Q_45_* : *RR-T-Vent* & *autres-paramètres*, Loiret 45)
* **Volume et période :** Après fusion des archives *RR-T-Vent* (*hauteur de précipitations quotidiennes — RR, températures — TN/TM/TX, vent moyen — FFM*) et *autres-paramètres* (*humidité relative — UN/UM*) sur le Loiret (*45*), on compte *855 114* lignes (*1 ligne = 1 station × 1 jour*) réparties sur *70* stations (`NUM_POSTE` — *numéro de poste* sur *8* chiffres), du *1950-01-01* au *2026-11-18* (*7 557* lignes sur *11* stations pour *2025–2026* et *847 557* lignes sur *70* stations pour *1950–2024*).
* **Unicité, bornes et cohérence :** *0* ligne hors Loiret (*45*), *0* date invalide (*AAAAMMJJ* — *année mois jour* au format *YYYYMMDD*), *0* doublon sur *(NUM_POSTE, AAAAMMJJ)*, *0* valeur hors bornes physiques (`RR` entre *0* et *300 mm*, `TN` — *température minimale* entre *-35 °C* et *45 °C*, `TX` — *température maximale* entre *-25 °C* et *50 °C*, `FFM` — *force du vent moyen* entre *0* et *60 m/s*, `UN` — *humidité relative minimale* et `UM` — *humidité relative maximale* entre *0* et *100 %*) et *0* anomalie de cohérence thermique (`TN > TX`).
* **Disponibilité des variables et codes qualité (`Q...` — *code qualité associé à chaque paramètre*, où *1.0* correspond à une donnée validée, *0.0* à non contrôlée, *2.0* à douteuse, *9.0* à non validée ou estimée, et *NaN* — *Not a Number / valeur manquante* à une donnée absente) :**
  * **Pluie (`RR`) :** *100,0 %* de disponibilité globale (*854 347* lignes en `QRR = 1.0`, *406* en `NaN`, *337* en `QRR = 9.0`, *24* en `QRR = 0.0` ; soit *361* lignes avec codes non standards *0.0* ou *9.0*).
  * **Températures (`TN`, `TX`, `TM` — *température moyenne*) :** *39,9 %* de disponibilité pour `TN` (*341 309* en `QTN = 1.0`, *513 800* en `NaN`, *4* en `QTN = 9.0`, *1* en `QTN = 0.0`) et `TX` (*341 298* en `QTX = 1.0`, *513 750* en `NaN`, *45* en `QTX = 0.0`, *16* en `QTX = 2.0`, *5* en `QTX = 9.0` ; soit *66* lignes en codes *0.0*, *2.0* ou *9.0*), tandis que `TM` n'est renseignée que sur *66 934* lignes (*66 323* en `QTM = 1.0`, *788 180* en `NaN`, *611* en `QTM = 9.0`).
  * **Vent et humidité (`FFM`, `UN`, `UM`) :** Disponibilité limitée à *5,1 %* des lignes (*43 810* en `QFFM = 1.0`, *811 301* en `NaN`, *3* en `QFFM = 9.0` ; *43 238* en `QUN = 1.0`, *811 297* en `NaN`, *579* en `QUN = 9.0` ; *28 712* en `QUM = 1.0`, *811 582* en `NaN`, et *14 820* en `QUM = 9.0`, soit *1,73 %* des *855 114* lignes totales et *34,04 %* des valeurs renseignées de `UM`).
* **Continuité des stations :** *32* stations sur *70* présentent au moins un trou calendaire (`> 1` jour entre deux dates consécutives d'une même station), pour un total de *78* coupures détectées (dont des interruptions longues de *6 575* jours à *FLEURY-LES-AUB.* entre *1957-03-31* et *1975-04-01*, *4 294* jours à *BONNY-SUR-L.* et *3 958* jours à *CHUELLES*).

### Source 4 : Données géographiques, BD TOPO (*Base de Données TOPographique*) & BD Forêt (*Base de Données FORÊT*) — WFS (*Web Feature Service*) Géoplateforme (`EPSG:2154` — *Lambert-93*) & fichiers locaux (Loiret 45)
* **Volume et périmètre :** Sur l'extraction rectangulaire `BBOX_LOIRET` (*boîte englobante* `545000, 6705000, 685000, 6815000` en `EPSG:2154`), le flux WFS charge *847* communes (`ADMINEXPRESS-COG-CARTO-PE.2026:commune`), *9* départements (`
ADMINEXPRESS-COG-CARTO-PE.2026:departement`), *186* casernes (`BDTOPO_V3:zone_d_activite_ou_d_interet`), *3 246* plans d'eau (`BDTOPO_V3:plan_d_eau`), *2 989* cours d'eau (`BDTOPO_V3:cours_d_eau`), *3 530* détails hydrographiques (`BDTOPO_V3:detail_hydrographique`) et *48 138* polygones de formation végétale (`LANDCOVER.FORESTINVENTORY.V2:formation_vegetale`), complétés par les fichiers locaux *Admin_forêt_donnees_carte_loiret.xlsx* (*326* lignes), *carroyage_dfci_loiret.xlsx* (*1 868* lignes — *Défense des Forêts Contre l'Incendie*) et *BDFORET_données.csv* (*24 466* lignes).
* **Filtrage strict sur le Loiret (45) :** Après isolement du polygone du département *45*, le périmètre retenu compte *287* communes (sur *847* de la BBOX), *74* casernes (sur *186*), *1 494* plans d'eau (sur *3 246*), *1 236* cours d'eau (sur *2 989*, soit *1 753* hors intersection stricte avec le polygone *45* sur l'extraction BBOX), *1 535* détails hydrographiques (sur *3 530*) et *21 119* polygones forêt (sur *48 138*).
* **Intégrité géométrique, jointure attributaire et export :** Toutes les couches affichent le CRS `EPSG:2154` et *0* géométrie vide. Sur l'extraction BBOX de la forêt, *198* géométries invalides ont été détectées et réparées via `make_valid` (*0* restante après réparation ; *0* invalide sur `foret_45`), et la jointure attributaire `foret_45` × *BDFORET_données.csv* sur `ID` conserve *21 119* lignes (*0* duplication) avec un taux d'appariement de *97,6 %*. Les *6* couches nettoyées du Loiret (*communes_45*, *casernes_45*, *plans_eau_45*, *cours_eau_45*, *details_hydro_45*, *foret_45*) (exportées dans `data/clean`)(*GeoPackage*).
* **Points d'attention :** L'écart entre *287* communes WFS filtrées sur le périmètre *45* et *326* lignes dans *Admin_forêt_donnees_carte_loiret.xlsx* reste à vérifier en détail (périmètre, lignes annexes ou communes de référence), et les sources secondaires *copernicus-bui-dc* (*fichiers .grib* à grande maille) et *OCS_GE* (*Occupation du sol à grande échelle*, *DIFF_D045_2023_2020* limité à *2020–2023*) ont été volontairement écartées.

### Test de croisement entre *BDIFF* et *Météo des forêts*
* **Justification de la couverture BDIFF (2006–2025, *163* feux dans le Loiret) :** *154* feux (*94,48 %*) n'ont pas de bulletin météo associé (contre *9* feux appariés, soit *5,52 %*), tout simplement parce que *BDIFF* couvre l'historique long depuis juin 2006 alors que le dispositif *Météo des forêts* n'existe que depuis juin 2024 et uniquement sur les saisons estivales.
* **Sur la période commune 2024–2025 (*9* feux dans le Loiret) :** Tous les incendies du Loiret retrouvent leur bulletin météo sans aucune perte (*100 %* de correspondance après remise au format sur 2 chiffres de *num_dep*), aussi bien sur la date de validité **J1** (`date_publication + 1 jour`) que sur **J2** (`date_publication + 2 jours`) : *0* feu a eu lieu en niveau *1* (Faible), *8* en niveau *2* (Modéré) et *1* en niveau *3* (Élevé), avec un écart nul (`0.0`) entre la prévision **J1** et **J2** sur l'ensemble des *9* incendies (en Centre-Val de Loire, *54* des *62* feux >= 2024 sont appariés ; en France entière, *2 612* des *3 908* feux >= 2024 sont appariés).
* **Vérification indépendante par niveau J1 (du 23 juin au 18 jullet 2025 — Loiret 45) :**


| Niveau J1 | Jours couverts | Jours avec feu | Jours sans feu | Total feux BDIFF |
|---|---|---|---|---|
| **Niveau 1** (Faible) | 91 | 0 | 91 | 0 |
| **Niveau 2** (Modéré) | 27 | 5 | 22 | 8 |
| **Niveau 3** (Élevé) | 2 | 1 | 1 | 1 |
| **Niveau 4** (Très élevé) | 0 | 0 | 0 | 0 |
| **Total (04/06/2025 → 01/10/2025)** | **120** | **6** | **114** | **9** |

* **Distinction entre « feu BDIFF » et « jour avec feu » :** Sur l'été 2025 dans le Loiret (*4 juin au 1er octobre*, *120* jours J1), on compte *6* jours avec feu pour *9* incendies (*114* jours sans feu), car 3 dates ont eu 2 feux (*2025-06-24*, *2025-06-25* et *2025-07-05*). Tous les feux de 2025 ont eu lieu entre le *24 juin* et le *18 juillet* (dernier feu de l'extraction BDIFF du Loiret), sans feu après cette date ni après le *1er octobre*. Sur l'ensemble de l'historique *2006–2025* (*163* feux), on a *137* jours distincts avec feu, dont *20* jours multi-feux (*46* feux).

* **Croisement avec la climatologie aux dates de feu (Loiret 45) :**
  * **Intégrité et couverture globale :** Les *163* incendies (répartis sur *137* jours distincts) donnent exactement *163* lignes après jointure (0 doublon), avec *0* feu sans station météo le jour même et une couverture globale assurée sur les *137* jours avec feu pour `RR` (*pluie*), `TX` (*température maximale*), `FFM` (*vent moyen*), `UN` (*humidité relative minimale*) et `UM` (*humidité relative maximale*).
  * **Pluie les jours de feu :** Aucun incendie ne survient un jour où *toutes* les stations actives du département relèvent plus de *5 mm* de pluie (*rr_min_dep > 5.0* : *0* cas), mais *18* cas présentent plus de *5 mm* sur *au moins une* station (*rr_max_dep > 5.0*, jusqu'à *29.8 mm* le *2006-07-19*), illustrant des écarts locaux de pluie au sein du département.
* **Signalement à part des jours hors couverture et des écarts :**
  * **Jours hors couverture :** Sur la fenêtre du *2025-06-04* au *2025-10-01*, on compte *0* jour hors couverture **J1** (*120* jours tous couverts). Sur l'ensemble de l'étendue historique *BDIFF* du Loiret (*2006-06-10* au *2025-07-18*), on dénombre *6 814* jours calendaires sans bulletin **J1** (*6 836* jours en Centre-Val de Loire et *7 065* jours en France entière), et *159* jours couverts sans feu dans le Loiret jusqu'au *2025-07-18*.
  * **Contrôle des écarts :** Sur la fenêtre *04/06/2025 → 01/10/2025*, l'écart est nul par rapport au repère attendu (*120* jours observés pour *120* attendus, soit un écart de *0* ; *6* jours avec feu pour *6* attendus, soit un écart de *0* ; *114* jours sans feu pour *114* attendus, soit un écart de *0*). De même, l'écart de prévision entre **J1** et **J2** est de *0* sur les *9* cas comparables du Loiret.

---

## 2. Règles de qualité retenues

| N° | Dimension | Ce que l'on contrôle | Règle à respecter | Seuil d'alerte (et justification) | Action en cas d'erreur |
|---|---|---|---|---|---|
| **RQ-01** | Validité géographique | *Code INSEE* dans *BDIFF* (toutes les lignes du Loiret) | Le code ne doit pas être vide, doit comporter 5 chiffres (en gardant le zéro devant) et exister dans le référentiel officiel INSEE. | *> 0 %* d'erreur (notre audit affiche *0 %* d'erreur sur les *90* communes du Loiret). | **Bloquer** le chargement et écarter la ligne en rejet. |
| **RQ-02** | Vraisemblance des mesures | *Surface parcourue (m2)* dans *BDIFF* (toutes les lignes) | La surface doit être renseignée, strictement supérieure à *0* et inférieure à *50 000 000* (soit 5 000 hectares maximum plausibles dans la région). | *> 1 %* de valeurs vides ou aberrantes (notre audit va de *5 m²* à *2 500 000 m²*, soit *0 %* hors limite). | **Alerter** et isoler les lignes suspectes pour vérification. |
| **RQ-03** | Unicité et format | Couple *(num_dep, date)* et *niveau_j1* dans *Météo des forêts* | Un seul bulletin par département et par jour (après remise sur 2 chiffres du numéro de département), et un *niveau_j1* compris entre *1* et *4*. | *> 0 %* de doublon après correction ou de note hors *{1..4}* (nos *105* codes bruts se ramènent bien à *96* départements sans doublon). | **Bloquer** en cas de doublon ou de niveau invalide. |
| **RQ-04** | Intégrité et bornes climatologiques | Clé *(NUM_POSTE, AAAAMMJJ)*, bornes physiques (`RR`, `TN`, `TX`, `FFM`, `UN`, `UM`), cohérence (`TN <= TX`) et grain après jointure | *0* doublon de clé, *0* valeur hors borne physique, *0* cas `TN > TX`, et conservation exacte du nombre de feux BDIFF (*163 -> 163*) après croisement. | *> 0* doublon, *> 0* hors borne, *> 0* `TN > TX` ou toute duplication de ligne BDIFF après jointure. | **Bloquer** la fusion ou le croisement en cas de doublon ou rupture de grain. |
| **RQ-05** | Qualité des capteurs et continuité | Codes qualité (`Q...` : *0.0*, *2.0*, *9.0*), trous calendaires (`> 1` jour) et pluies locales un jour de feu (`rr_max_dep > 5 mm`) | Tracer les valeurs non validées/estimées (`9.0`, notamment *14 820* lignes sur `QUM`), les *78* coupures de stations et les *18* cas avec pluie locale `> 5 mm`. | *> 20 %* de valeurs non validées (`code != 1.0`) sur une variable utilisée ou trou calendaire sur une série cible. | **Alerter** et documenter la limite avant toute analyse ou modélisation. |
| **RQ-06** | Conformité spatiale et géométrique (`EPSG:2154`) | CRS (*Coordinate Reference System* — système de coordonnées), géométries vides/invalides, périmètre *45* et jointure *ID* forêt | CRS `EPSG:2154`, *0* géométrie vide, réparation des géométries invalides via `make_valid`, filtrage sur le polygone *45* et contrôle du taux d'appariement attributaire. | *> 0* géométrie vide, CRS différent de `EPSG:2154`, géométrie invalide non réparée ou perte de grain lors de la jointure *ID*. | **Réparer / filtrer** et tracer toute réserve (notamment l'écart *287* vs *326* communes).

---

## 3. Bilan : ce que ces données permettent d'affirmer (et leurs limites)

* **Ce que nous pouvons affirmer avec certitude :**
  * **La carte et l'ampleur des feux (2006–2025) :** Grâce à des codes communes propres à *100 %* et des surfaces systématiquement renseignées, nous pouvons situer précisément les *163* incendies du Loiret à l'échelle de la commune et mesurer leur étendue (jusqu'à *250 hectares* pour le plus grand).
  * **Le lien avec les alertes météo récentes (2024–2025) :** Sur les étés récents, chaque feu recensé dans le département correspond bien à un bulletin *Météo des forêts* valide, sans aucun décalage de date ni donnée perdue (sur la validité **J1** comme **J2**, avec *120* jours contrôlés du 4 juin au 1er octobre 2025 dont *6* jours avec feu et *114* jours sans feu).
  * **La conformité technique des relevés climatologiques du Loiret :** Les *855 114* relevés journaliers (*1950–2026*) ne comportent ni doublon de clé, ni dépassement de bornes physiques, ni inversion `TN > TX`, et couvrent *137/137* jours de feu BDIFF avec les *3* stations complètes (*Amilly*, *Orléans*, *Villemurlin*).
  * **La disponibilité d'un socle géographique propre sur le Loiret (45) :** Les couches filtrées sur le département *45* (*287* communes, *74* casernes, *1 494* plans d'eau, *1 236* cours d'eau, *1 535* détails hydrographiques et *21 119* polygones forêt avec *97,6 %* d'appariement attributaire) sont en `EPSG:2154`, sans géométrie vide ni invalide après réparation, et enregistrées dans `data/clean/bdtopo_hydro_45.gpkg`.

* **Ce que ces données ne permettent pas de dire :**
  * **L'origine des départs de feu :** Comme la cause (*Nature*) manque dans *82,96 %* des dossiers du Loiret, il serait faux de vouloir chiffrer la part d'accidents ou d'actes malveillants.
  * **La fiabilité des alertes sur vingt ans (2006–2023) :** *Météo des forêts* étant un dispositif récent (*94,48 %* des feux historiques n'ont pas de bulletin associé), il faut obligatoirement s'appuyer sur les relevés quotidiens des stations Météo-France pour reconstituer le danger météo sur l'ensemble de la période.
  * **La couverture homogène de tous les capteurs et séries :** Le vent (`FFM`) et l'humidité (`UN`, `UM`) ne couvrent que *5,1 %* des lignes totales, *32* stations sur *70* ont des trous calendaires (78 coupures au total), et *14 820* lignes de `QUM` portent le code *9.0* (non validé ou estimé).
  * **Les écarts de risque et de pluie d'une commune à l'autre :** Bien que les feux soient localisés à l'échelle de la commune dans *BDIFF*, le niveau *Météo des forêts* est départemental et la pluie peut varier fortement au sein du Loiret un même jour (*18* cas avec `rr_max_dep > 5 mm` sur au moins une station alors qu'`rr_min_dep > 5.0` vaut *0*).
  * **L'équivalence directe entre toutes les listes communales et les sources écartées :** L'écart entre *287* communes WFS filtrées sur le *45* et *326* lignes dans *Admin_forêt_donnees_carte_loiret.xlsx* demande une vérification complémentaire, et les jeux écartés (*copernicus-bui-dc* et *OCS_GE*) ne sont pas intégrés à l'analyse.

---

## 4. Fichiers utilisés et étapes pour relancer le notebook

* **Fichiers sources utilisés :**
  * **Incendies (BDIFF) — dossier data\brutes\bdiff :** Incendies_france entiere_2006-2015.csv et Incendies_france entiere_2016-2025.csv (*163* feux dans le Loiret, *883* en Centre-Val de Loire, *52 811* en France entière).
  * **Prévisions (Météo des forêts) — dossier data\brutes\météo-des-forêts :** mdf_2024.csv (*120* bulletins / dép.), mdf_2025.csv (*120* bulletins / dép.) et mdf_2026.csv (*131* bulletins / dép.).
  * **Climatologie Météo-France — dossier data\brutes\données climatologiques :** Q_45_latest-2025-2026_autres-parametres.csv.gz, Q_45_latest-2025-2026_RR-T-Vent.csv.gz, Q_45_previous-1950-2024_autres-parametres.csv.gz et Q_45_previous-1950-2024_RR-T-Vent.csv.gz (*855 114* lignes sur *70* stations du *1950-01-01* au *2026-11-18*).
  * **Données géographiques — dossiers admin_express, carroyage_2km_DFCI et BD_forets :** Admin_forêt_donnees_carte_loiret.xlsx, carroyage_dfci_loiret.xlsx et BDFORET_données.csv, complétés par les flux WFS Géoplateforme (EPSG:2154) et exportés vers data\clean\bdtopo_hydro_45.gpkg.
  * **Sources écartées (tracées pour conformité) :** copernicus-bui-dc (3 fichiers .grib — maille trop large) et OCS_GE (DIFF_D045_2023_2020 — limité à l'évolution *2020–2023*).

  https://oxymis-my.sharepoint.com/:f:/r/personal/t_barthelemy_hetic_eu/Documents/data?d=wd6f969ce93764799b1b7f560204f6171&csf=1&web=1&e=hTJOs0

  ---
* **Étapes pour relancer les notebooks (`scripts_audit_qualite_et_cles.ipynb`, `scripts_audit_qualite_donnees_climato`, `scripts_audit_qualite_autres_sources`) :**
  1. Vérifier que l'environnement Python dispose des bibliothèques *pandas*, *numpy*, *geopandas* et *shapely*.
  2. Vérifier que les chemins correspondent à l'arborescence locale.
  3. Exécuter séquentiellement les cellules.