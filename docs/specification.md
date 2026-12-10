# Spécification du projet — Préparation de la saison feux de forêt 2027 (SDIS 45 — Loiret)

## 1. Contexte, commanditaire et décision à éclairer
La direction du Service Départemental d'Incendie et de Secours du Loiret (SDIS 45)** prépare la saison estivale des feux de forêt 2027** sous contrainte budgétaire et de disponibilité des moyens. Le projet doit éclairer deux arbitrages opérationnels majeurs, en situant le Loiret par rapport à la région **Centre-Val de Loire** et au **territoire national** : **identifier les secteurs et périodes prioritaires où concentrer les moyens** de prévention et de lutte, et **calibrer le seuil de déclenchement du dispositif renforcé** (en analysant la pertinence du seuil *Météo des forêts* et de l'indice historique FWI face aux départs de feu réels).

---

## 2. Questions analytiques retenues et questions écartées

*(Note : la réorganisation définitive des 10 questions initiales V0 est tracée dans le ticket GitHub [#11](https://github.com/abdelbasirmn/feux-de-foret-centre-val-de-loire/issues/11) et la PR #12.)*

### Questions retenues (périmètre cible)
| ID | Question analytique | Statut proposé | Proposée par | Critère de succès (ce qui permet de trancher) |
| :--- | :--- | :--- | :--- | :--- |
| **Q01** | Quelles zones du Loiret faut-il renforcer en priorité ? | Principale | Équipe projet (V0) | Classement des communes/secteurs selon la fréquence des feux, les surfaces brûlées (*BDIFF*), la sensibilité des peuplements (*BD Forêt® V2*) et l'exposition au danger météo (*FWI*)|
| **Q06** | Quel niveau de danger devrait déclencher le dispositif renforcé dans le Loiret ? | Principale | Équipe projet (V0) | Comparaison des taux de feux captés vs faux positifs selon les classes d'indice *FWI* (*2006–2025*) et les niveaux *Météo des forêts* (*2024–2026*). |
| **Q07** | À quelles périodes de l'année faut-il renforcer les moyens en priorité ? | Principale | Équipe projet (V0)[cite: 126] | Distribution mensuelle et saisonnière des départs de feu, des surfaces parcourues et des pics de sécheresse/danger sur *2006–2025*. |
| **Q08** *(fusion Q10)* | La relation entre les niveaux de danger annoncés et les départs de feu est-elle la même dans le Loiret et dans les autres départements (régional et national) ? | Principale (fusion proposée avec Q10) | Équipe projet (V0)[cite: 126] | Comparaison des taux d'incendies par niveau *Météo des forêts* et par période entre le Loiret (*45*), le Centre-Val de Loire et la France entière. |
| **Q02** | Quelles caractéristiques du territoire favorisent les incendies ? | Secondaire | Équipe projet (V0)[cite: 126] | Croisement des communes touchées avec les essences inflammables (*BD Forêt® V2*), la densité de population (*ADMIN EXPRESS*) et les conditions météo locales. |
| **Q04** | Les niveaux de danger annoncés par la Météo des forêts correspondent-ils aux départs de feu observés ? | Secondaire | Équipe projet (V0) | Mesure de concordance en validité *J1* et *J2* sur la période commune *2024–2025* (*9* feux dans le Loiret, *54* en région, *2 612* au national). |
| **Q05** | Quels facteurs peuvent expliquer les départs de feu, notamment lorsque le danger annoncé est faible ? | Secondaire | Équipe projet (V0) | Analyse du contexte pluviométrique (*RR* sur fenêtres glissantes), thermique (*TX*), venteux (*FFM*) et territorial lors des feux survenus sous danger faible ou modéré. |

### Questions écartées ou mises en réserve (et motif)
*   **Q03 — *Quels moyens le SDIS du Loiret possède-t-il et quelles sont ses principales contraintes ?*** : **Écartée / maintenue uniquement en limite documentée**. Aucune donnée ouverte ne renseigne les effectifs humains, le parc d'engins, les budgets ou la disponibilité opérationnelle des casernes.
*   **Q09 — *Dans quelle mesure les autres départements peuvent-ils renforcer les moyens du Loiret ?*** : **Écartée** . Absence totale de données publiques sur les conventions inter-départementales et l'historique des renforts de colonnes mobiles.
*   **Q10 — *Quelles différences entre le Loiret et les autres départements pourraient nous aider à améliorer notre dispositif ?*** : **Fusionnée avec Q08**  pour éviter la redondance sur la comparaison inter-départementale, la partie organisationnelle interne des autres SDIS n'étant pas accessible.

---

## 3. Inventaire des sources retenues et écartées

### Sources retenues
| Source | Usage exact dans le projet | Période | Granularité | Mode de récupération / Fichiers | Référence fiche |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **BDIFF** | Historique officiel des incendies réels (localisation, dates d'alerte, surfaces parcourues et forestières) pour le Loiret, la région et la France. | *2006-01-01* au *2025-12-31* (*2006-06-10* au *2025-07-18* dans le 45) | 1 ligne = 1 incendie (*Commune* / *Code INSEE* × *Date de première alerte*) | Téléchargement portail *bdiff.agriculture.gouv.fr* (*Incendies_france entiere_2006-2015.csv* & *2016-2025.csv*)| [Fiche-bdiff.md](./sources/fiche-bdiff.md) |
| **Copernicus CEMS / EFFIS (FWI ERA5)** | Réanalyse historique de l'indice de danger météorologique FWI (*fwinx*) sur 20 ans (*fwi_maille* localisée via centroïde forestier communal + agrégats départementaux *fwi_mean*, *fwi_max*, glissement *7 j* / *14 j*) pour calibrer un seuil local sur le Loiret. | *2006-01-01* au *2025-12-31* | Grille météo (*0,25°*, *20* points couvrant le Loiret) × *Jour* | Extraction EWDS / CDS (2 archives GRIB décennales *2006–2015* et *2016–2025*) | [Fiche-copernicus-cems-FWI.md](./sources/fiche-copernicus-cems-FWI.md) |
| **Météo des forêts** | Référentiel récent des niveaux de danger officiels (*1* à *4*) en prévision *J1* et *J2* pour comparer le Loiret au régional et au national. | Campagnes estivales *2024–2026* (*371* jours publiés) | *Département* × *Date de validité (J1/J2)* | Téléchargement open data Météo-France (*mdf_2024.csv*, *mdf_2025.csv*, *mdf_2026.csv*) | [fiche_météo_des_forêts](./sources/fiche_météo_des_forêts) |
| **Données climatologiques Météo-France** | Complément ponctuel et contrôle physique au sol (pluies *RR*, températures *TX*, vent *FFM*, humidité *UN*/*UM*). | *1950-01-01* au *2026-11-18* (aligné sur *2006–2025*) | *Station (NUM_POSTE)* × *Jour* (*70* stations dans le 45) | Téléchargement *meteo.data.gouv.fr* (*Q_45_*_RR-T-Vent.csv.gz* & *autres-parametres.csv.gz*) | [fiche_donnees_climatologiques.md](./sources/fiche_donnees_climatologiques.md) |
| **BD Forêt® V2** | Qualification de la vulnérabilité combustible selon les formations végétales et essences forestières. | Cartographie *2012–2013* (version V2) | Polygone de peuplement forestier (*21 119* polygones dans le 45) | Flux WFS Géoplateforme IGN + export attributaire *BDFORET_données.csv* | [fiche-bd-foret.md](./sources/fiche-bd-foret.md) |
| **ADMIN EXPRESS** | Référentiel des contours officiels des communes et du département (*45*), codes INSEE, population et superficie. | Version *V4.0* | *Commune* (*287* géométries filtrées / *325* communes référentiel Excel) | Flux WFS Géoplateforme IGN + *Admin_forêt_donnees_carte_loiret.xlsx* | [fiche-admin-express.md](./sources/fiche-admin-express.md) |
| **BD TOPO® IGN (couches ciblées)** | Localisation des *74* Centres d'Incendie et de Secours (CIS) et des plans/cours d'eau du Loiret (*bdtopo_hydro_45.gpkg*). | Millésime courant Géoplateforme | Entité géographique vectorielle (*EPSG:2154*) | Flux WFS Géoplateforme IGN (export nettoyé *data/clean/bdtopo_hydro_45.gpkg*) | [fiche_ign_bd_topo.md](./sources/fiche_ign_bd_topo.md)|

### Sources écartées
| Source | Motif d'exclusion | Référence fiche |
| :--- | :--- | :--- |
| **Copernicus Sentinel-2 (NDVI / NDWI)** | Volumétrie trop élevée (500 Mo à 1 Go par tuile) et prétraitements radiométriques/nuageux trop lourds pour la durée du projet. | [fiche_copernicus_sentinel-2.md](./sources/fiche_copernicus_sentinel-2.md) |
| **OCS GE (Loiret, *DIFF_D045_2023_2020*)** | Le fichier disponible ne décrit que les changements d'occupation du sol entre 2020 et 2023 et non l'état complet du territoire ; redondant avec *BD Forêt® V2* et *ADMIN EXPRESS*. | [fiche-ocs-ge.md](./sources/fiche-ocs-ge.md) |
| **BD ALTI® IGN (MNT 25 m)** | Le Loiret étant un département au relief majoritairement plat et *BDIFF* n'ayant pas de localisation infra-communale, le calcul de pente par maille a été écarté pour alléger le pipeline. | [fiche_ign_bd_alti.md](./sources/fiche_ign_bd_alti.md)|
| **Carroyage DFCI 2 km** | Non mobilisé dans le modèle cible final (conservé uniquement en couche de référence dans *bdtopo_hydro_45.gpkg*) : *BDIFF* étant au grain communal, le passage à la maille 2 km introduit un biais d'attribution sans gain décisionnel immédiat. | [fiche-carroyage-dfci-2km.md](./sources/fiche-carroyage-dfci-2km.md) |
| **Copernicus CEMS partiel (*copernicus-bui-dc* 2025)** | Remplacé par l'extraction homogène sur 20 ans (*2006–2025*) de l'indice global *Copernicus CEMS FWI*. | Tracé dans *rapport_qualite_v3.md* |

---

## 4. Écarts entre la donnée idéale et les données disponibles

| Question | Dimension | Donnée idéale | Donnée disponible | Écart constaté |
| :--- | :--- | :--- | :--- | :--- |
## 4. Écarts entre la donnée idéale et les données disponibles (ligne Q01 / Q02)
| **Q01 / Q02** (Zones & facteurs territoriaux) | **Grain spatial** | Coordonnée GPS exacte du point d'éclosion ou carreau DFCI *2 × 2 km* de chaque feu. | Grain communal (*Code INSEE* dans *BDIFF*) rattaché par **centroïde forestier** (*BD Forêt® V2*) à la grille météo *0,25°* (*20* mailles *Copernicus FWI* sur le 45). | Impossible d'attribuer un incendie à un carreau DFCI exact ; l'indice météo *fwi_maille* reste une approximation à l'échelle du massif communal (*149/163* feux sur *11* mailles distinctes + *14* feux en repli départemental). |
| **Q01 / Q02** | **Attributs feux** | Cause exacte de chaque départ de feu (*Nature*) et type de peuplement touché renseignés à 100 %. | *Nature* absente à *82,96 %* dans le Loiret ; *Type de peuplement* vide à *100 %*. | Impossibilité de modéliser directement le facteur humain déclencheur à partir de *BDIFF*. |
| **Q06 / Q04** (Seuil & concordance danger) | **Période historique** | Bulletins officiels *Météo des forêts* disponibles sur 20 ans (*2006–2025*) pour calibrer le seuil sur l'ensemble des feux[cite: 127, 130]. | *Météo des forêts* disponible uniquement à partir de juin *2024* (*9* feux appariés sur *163*, soit *94,48 %* hors couverture). | L'échantillon *Météo des forêts* sur le Loiret seul (*9* feux en 2025) est trop étroit pour calibrer un seuil statistique sans le relais de *Copernicus FWI (2006–2025)*. |
| **Q06 / Q01** | **Contraintes SDIS** | Effectifs de sapeurs-pompiers disponibles par jour, engins par CIS et budget d'activation du dispositif renforcé[cite: 125, 126]. | Localisation géographique des *74* casernes (*BD TOPO®*), sans donnée RH, matérielle ou financière. | Le calibrage du seuil ne peut pas intégrer le coût financier en euros ni le taux de sollicitation réel des casernes| **Q07 / Q08** | **Fraîcheur** | Données d'incendies consolidées incluant la saison estivale *2026* complète. | *BDIFF* consolidé jusqu'au *31/12/2025* (dernier feu Loiret le *18/07/2025*), alors que *Météo des forêts* couvre jusqu'au *05/10/2026*. | La saison *2026* est analysable côté prévision météo mais ne peut pas encore être confrontée aux feux observés *2026*. |

---

## 5. Décisions face aux données manquantes

| Ce qui manque | Décision prise | Justification | Ce que la décision coûte | Renvoi |
| :--- | :--- | :--- | :--- | :--- |
## 5. Décisions face aux données manquantes (lignes 1 et 2)
| **Historique *Météo des forêts* avant juin 2024** (*154/163* feux non couverts) | **Approximer (relais historique)** via la réanalyse *Copernicus CEMS FWI (2006–2025)* (*fwi_maille*, *fwi_mean*, *fwi_max*, fenêtres glissantes *7 j* / *14 j*) et les stations Météo-France (*RR*, *TX*, *FFM*, *UN*/*UM*). | Permet de couvrir *100 %* des *163* incendies du Loiret sur 20 ans avec un indice physique continu (*0* trou calendaire, *fwi_mean* = *23,96* les jours de feu vs *5,65* sans feu). | L'indice *FWI* Copernicus utilise les seuils européens CEMS et une maille régionale *0,25°*, qui ne sont pas strictement identiques aux niveaux départementaux français (*1* à *4*). | *rapport_qualite_v3.md* (Section 2 & 4) |
| **Localisation GPS précise des départs de feu** (limitée au *Code INSEE* dans *BDIFF*) | **Approximer** en rattachant chaque commune à sa maille Copernicus via son **centroïde forestier** (*BD Forêt® V2* ∩ *communes_45*, repli communal puis repli départemental sur *14* communes hors WFS *287/325*) et en croisant avec les peuplements forestiers (*BD Forêt® V2*). | Préserve la différenciation spatiale entre massifs du Loiret (*11* mailles touchées, écart moyen de *2,17* points entre *fwi_maille* et *fwi_mean*) sans dupliquer les feux. | Perte de précision infra-communale : au sein d'une grande commune forestière, on ne distingue pas le carreau DFCI exact touché. | *matrice.md* (Points de vigilance) |
| **Variables vent (*FFM*) et humidité (*UN*/*UM*) absentes sur 67 stations Météo-France**| **Approximer** l'usage des stations aux variables universelles (*RR* pluie à *100 %*) et aux *3* stations complètes (*Amilly*, *Orléans*, *Villemurlin*). | Évite d'interpoler ou de reconstruire un IFM biaisé sur des postes dépourvus de capteurs. | La finesse météo locale au sol (vent et humidité) reste limitée à trois secteurs du département. | *rapport_qualite_v3.md* (Section 1, Source 4) |
| **Effectifs humains, engins, budgets et conventions de renfort du SDIS 45** | **Renoncer** à la modélisation budgétaire et RH (écarter *Q03* et *Q09* de l'analyse quantitative). | Données internes non publiées en open data et impossibles à collecter dans le calendrier du projet. | Les recommandations de calibrage du seuil s'exprimeront en **nombre de jours d'activation** et en **part de feux/surfaces couverts**, et non en coût financier ou effectifs mobilisés. | *matrice.md*|
| **Cause des incendies (*Nature* manquante à *82,96 %* dans *BDIFF*)** | **Renoncer** à toute ventilation statistique par cause d'origine humaine ou accidentelle. | Taux de lacune trop élevé rendant tout pourcentage non représentatif et trompeur. | L'analyse explique la **prédisposition météorologique et territoriale** aux incendies, sans démontrer le facteur déclencheur initial. | *rapport_qualite_v3.md* (Section 4).|

---

## 6. Règles de qualité et de nettoyage retenues

| N° | Dimension | Ce que l'on contrôle | Règle à respecter | Seuil d'alerte (et justification) | Action en cas d'erreur |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **RQ-01** | Validité géographique | *Code INSEE* dans *BDIFF* et emprise spatiale de la grille *Copernicus FWI* | Code INSEE valide sur 5 chiffres appartenant au département *45* (*90* communes) ; points de grille FWI bornés sur l'emprise du Loiret (*20* points). | *> 0 %* d'erreur ou point hors emprise (*0 %* constaté à l'audit). | **Bloquer** le chargement et isoler la ligne en rejet. |
| **RQ-02** | Complétude et unicité spatio-temporelle | Clé *(Année, Numéro, dep)* dans *BDIFF*, clé *(date, latitude, longitude)* dans *FWI* et appariement *FWI × BDIFF*| *0* doublon, *0* jour manquant sur *2006–2025* (*7 305* jours), *0* *NaN* sur *FWI* et *100 %* d'appariement *FWI × BDIFF* (*163/163*) sans duplication de ligne. | *> 0* doublon, *> 0* jour manquant ou perte/multiplication de lignes à la jointure. | **Bloquer** la fusion ou le croisement en cas de rupture de série ou de grain. |
| **RQ-03** | Vraisemblance physique | *Surface parcourue (m2)* dans *BDIFF* et valeurs *FWI* | *Surface parcourue > 0* et *< 50 000 000 m²* (*5 000 ha*) ; indice *FWI >= 0* (*0* valeur négative, plage observée *0.00* à *67.84*). | *> 0* valeur *FWI < 0* ou *> 1 %* de surfaces aberrantes. | **Alerter** et isoler les lignes suspectes pour vérification. |
| **RQ-04** | Cohérence des référentiels comparatifs (*MDF* & *Stations*) | Normalisation *num_dep* (2 chiffres), harmonisation *nom_dep*/*dep_nom*, validité *J1/J2* dans *Météo des forêts* et bornes physiques stations (*TN <= TX*) | *0* doublon *(num_dep, date)*, niveaux dans *{1, 2, 3, 4}*, jointure stricte sur la **date de validité J1/J2**, *0* inversion *TN > TX* et traçabilité des trous stations (*78* coupures). | *> 0* doublon/note invalide ou *> 20 %* de données non validées sur une variable station. | **Alerter**, corriger le formatage à l'ingestion et cantonner *MDF* au cadrage comparatif *2024–2026*. |
| **RQ-05** | Conformité spatiale et géométrique (*EPSG:2154*) | Système de coordonnées (CRS), géométries vides/invalides et jointure *ID* forêt| Projection unique *EPSG:2154*, *0* géométrie vide, réparation topologique via *make_valid* (*198* polygones forêt réparés) et conservation du grain (*21 119* polygones). | *> 0* géométrie vide ou invalide non réparée. | **Réparer / filtrer** et documenter les écarts de référentiel communal (*287* géométries WFS vs *325* communes Excel). |

---

## 7. Règles de gestion

*   **RG-01 — Préservation intégrale des événements *BDIFF* :** Tout incendie recensé dans *BDIFF* sur le périmètre étudié est conservé dans les comptages d'événements et de surfaces parcourues, y compris lorsque *Surface forêt (m2) = 0* (feu ayant parcouru des terres boisées ou surfaces naturelles/agricoles hors définition forestière stricte) ou lorsqu'une fiche porte la mention *« Données partielles ou non valides »*.
*   **RG-02 — Non-comparabilité directe des sous-surfaces avant et après 2023 :** En raison de l'évolution du formulaire *BDIFF* à partir de la campagne *2023* (catégories *hors aire méditerranéenne* applicables au Loiret), les analyses historiques *2006–2025* s'appuient exclusivement sur les deux indicateurs homogènes sur 20 ans : *Surface parcourue (m2)* et *Surface forêt (m2)*.
*   **RG-03 — Définition d'un « feu naissant » (proxy opérationnel) :** Est qualifié de **feu naissant** tout incendie dont la *Surface parcourue (m2)* est inférieure ou égale à *10 000 m²* (*1 hectare*), et de **feu significatif / étendu** tout incendie dépassant *1 hectare*.
*   **RG-04 — Alignement temporel des bulletins *Météo des forêts* :** Un bulletin publié le jour **j** est rattaché aux incendies de la date **J+1** pour l'indicateur *niveau_j1* et de la date **J+2** pour l'indicateur *niveau_j2* (jamais à la date de publication).
*   **RG-05 — Classification du danger *Copernicus FWI* :** Les valeurs journalières *FWI* (agrégées au niveau des *20* points de grille du Loiret) sont ventilées selon les 6 classes officielles CEMS/EFFIS :
    *   *Très faible* : *< 5.2*
    *   *Faible* : *5.2* à *< 11.2*
    *   *Modéré* : *11.2* à *< 21.3*
    *   *Élevé* : *21.3* à *< 38.0*
    *   *Très élevé* : *38.0* à *< 50.0*
    *   *Extrême* : *>= 50.0*
*   **RG-06 — Simulation de seuil de déclenchement du dispositif renforcé :** Pour chaque seuil (ex. *FWI >= 21.3* ou *niveau_j1 >= 2*), un jour est classé en :
    *   *Vrai positif (alerte utile)* : indice $\ge S$ et au moins un feu recensé dans *BDIFF*.
    *   *Faux positif (fausse alerte)* : indice $\ge S$ et aucun feu recensé dans *BDIFF*.
    *   *Faux négatif* : indice $< S$ malgré au moins un feu recensé dans *BDIFF*.

---

## 8. Réglementation, conformité et limites d'usage

*   **Licences et attribution :** Toutes les sources mobilisées sont publiées sous **Licence Ouverte / Open Licence v2.0 (Etalab)** (Ministère de l'Agriculture / BDIFF, Météo-France, IGN) ou sous **Licence Copernicus** (accès libre et gratuit avec mention de la source). Conformément aux mentions légales de *BDIFF*, toute diffusion des résultats mentionne explicitement la source *bdiff.agriculture.gouv.fr*.
*   **Données personnelles et sensibilité (RGPD) :** Les jeux de données retenus sont des données environnementales, météorologiques et statistiques agrégées à la commune ou à la grille. Ils ne contiennent **aucune donnée à caractère personnel** (ni identité de requérant, ni plaque d'immatriculation, ni nom d'agent SDIS, ni adresse précise d'habitation). L'exclusion des données internes RH/opérationnelles des casernes écarte également tout risque de confidentialité opérationnelle.
*   **Limites d'usage décisionnel :**
    *   Les seuils calculés à partir de *Copernicus FWI (2006–2025)* constituent un **outil statistique d'aide à la décision** pour calibrer l'alerte interne du SDIS 45 ; ils ne se substituent pas à l'expertise des prévisionnistes de Météo-France ou tout autre seuil règlementaire.
    *   En l'absence des causes (*Nature* absente à *82,96 %*), les corrélations observées entre météo, végétation et incendies mesurent une **exposition au risque** et non une causalité directe des mises à feu.

---

## 9. Profil chiffré des données

### Synthèse des volumes et complétude par source (périmètre Loiret - 45)
| Source | Lignes retenues | Colonnes clés | Période couverte | Taux de complétude / qualité |
| :--- | :--- | :--- | :--- | :--- |
| **BDIFF (*Incendies*)** | *163* incendies dans le Loiret (*883* en Centre-Val-de-Loire (CVL), *52 811* en France) sur *90* communes et *137* jours distincts | *Année*, *Numéro*, *Code INSEE*, *Date de première alerte*, *Surface parcourue (m2)*, *Surface forêt (m2)*[cite: 127] | *2006-06-10* au *2025-07-18* (Loiret) / *2006–2025* (France) | *100 %* sur localisation, dates et surfaces ; *0* doublon ; *Nature* renseignée à *17,04 %* seulement. |
## 9. Profil chiffré des données (ligne Copernicus CEMS FWI)
| **Copernicus CEMS (*FWI*)** | *146 100* observations (*7 305* jours × *20* points de grille dans le 45) | *date*, *latitude*, *longitude*, *fwinx* (*FWI*), *fwi_maille* (via centroïde forestier), *fwi_mean_7j* | *2006-01-01* au *2025-12-31* (*20* ans continus) | *100 %* complet (*0* jour manquant, *0* *NaN*, *0* valeur négative) ; plage *0.00* à *67.84* (médiane *1.52*, moyenne *5.99*) ; *163/163* feux appariés (*149* centroïdes forestiers + *14* replis). |
| **Météo des forêts (*MDF*)** | *371* bulletins publiés pour le Loiret (*35 616* lignes sur *96* départements France)| *date*, *num_dep*, *nom_dep*, *niveau_j1*, *niveau_j2* | Étés *2024–2026* (*2024-06-03* au *2026-10-05* en publication)| *100 %* valide (*1* à *4*) après normalisation de *num_dep* et alignement sur validité *J1/J2*. |
| **Climatologie Météo-France** | *855 114* relevés (*70* stations) dont *239 540* lignes (*44* stations) sur *2006–2025*[cite: 127, 130] | *NUM_POSTE*, *AAAAMMJJ*, *RR*, *TX*, *FFM*, *UN*, *UM* + codes qualité *Q...* | *1950-01-01* au *2026-11-18* | *RR* à *100 %*, *TX* à *39,9 %*, *FFM*/*UN*/*UM* à *5,1 %* (concentrés sur *3* stations complètes) ; *78* trous calendaires sur *32* stations. |
| **Socle Géo (*BD Forêt®*, *ADMIN EXPRESS*, *BD TOPO®*)** | *287* communes WFS (*325* Excel), *21 119* polygones forêt, *74* CIS, *4 265* entités hydro | *INSEE_COM*, *CODE_TFV*, *ESSENCE*, géométries *EPSG:2154*| Millésime courant (*2012–2013* pour BD Forêt V2)| *100 %* géométries valides après *make_valid* (*198* réparées) ; *97,6 %* d'appariement attributaire forêt. |

### Exemples d'anomalies et cas limites relevés à l'audit
*   **Décalage de date dans *Météo des forêts* :** Un bulletin publié le *2025-07-01* porte le niveau *3* (Élevé) pour sa validité *J1* du *2025-07-02* (jour de l'incendie n° 5016 à Ouzouer-sur-Trézée). Une jointure sur la date de publication aurait faussé l'alignement.
*   **Variations de schéma et de format (*MDF*) :** La colonne du nom de département change de nom entre campagnes (*nom_dep* sur 67,65 % des lignes vs *dep_nom* sur 32,35 %), et le code département perd son zéro initial (*1* à *9* au lieu de *01* à *09*), générant *105* codes bruts pour *96* départements avant nettoyage.
*   **Incendies avec *Surface forêt = 0* (*BDIFF*) :** Dans le Loiret, *38* incendies recensés affichent *Surface forêt (m2) = 0* tout en présentant une *Surface parcourue (m2)* importante (ex. *100 000 m²* à Saint-Firmin-des-Bois en 2019), correspondant à des feux de terres boisées ou végétation naturelle hors critères forestiers stricts.
*   **Épisodes extrêmes et multi-feux :** Le pic historique *FWI* atteint *67.84* en 2015, tandis que les étés *2019* (Manchecourt *250 ha*, Pressigny-les-Pins *111 ha*) et *2022* (*11 août 2022* : épisode multi-feux simultané à Bouzy-la-Forêt *40 ha* et Sainte-Geneviève-des-Bois *6 ha*) concentrent une large part des surfaces brûlées.
*   **Écart de référentiel communal :** L'extraction WFS *ADMIN EXPRESS* strictement filtrée sur le polygone départemental retourne *287* communes contre *325* communes dans le fichier tabulaire de référence *Admin_forêt_donnees_carte_loiret.xlsx* (écart documenté et conservé dans les contrôles).

---

## 10. Architecture technique retenue

### Choix de la stack technique (Journal des décisions, 20/11/2026)
*   **Environnement de traitement & stockage :** *
...
*   **Restitution décisionnelle :** **Power BI** (modèle en étoile / tables analytiques Gold exportées pour les visuels et mesures DAX).

### Flux de données par couche
***text
[Sources Brutes : data/brutes/]
  ├── bdiff/Incendies_france entiere_2006-2015.csv & 2016-2025.csv
  ├── copernicus cems_ FWI/ (2 fichiers GRIB 2006-2015 & 2016-2025)
  ├── météo-des-forêts/mdf_2024.csv, mdf_2025.csv, mdf_2026.csv
  ├── données climatologiques/Q_45_* (RR-T-Vent & autres-parametres)
  └── Géo IGN (WFS Géoplateforme + BDFORET_données.csv + Admin_forêt_donnees_carte_loiret.xlsx)
         │
         ▼  (Notebooks d'audit qualité, normalisation clés, projection EPSG:2154)
[Couche Clean / Silver : data/clean/ & tables Delta Silver]
  ├── bdiff_45_clean.csv (163 feux 45) + périmètres CVL (883) & France (52 811)
  ├── fwi_45_clean (146 100 obs. grille × jour, 2006–2025)
  ├── mdf_45_clean.csv (validité J1/J2 alignée, 2024–2026)
  ├── climato_45_clean (stations 45 & fenêtres glissantes RR 7j/14j/30j)
  └── bdtopo_hydro_45.gpkg (communes, forêts, 74 CIS, hydrographie en EPSG:2154)
         │
         ▼  (Jointures spatio-temporelles : Code INSEE, date_alerte, date_validite)
[Couche Consolidée & Analyse / Gold : tables analytiques cibles]
  ├── mart_risque_departement_jour_45 (série continue 2006–2025 : FWI max/moy, RR, MDF J1/J2, nb_feux, surface_ha)
  ├── gold_feux_loiret (163 feux enrichis avec FWI jour J et J-7, météo station, niveau MDF)
  ├── gold_communes_exposition_45 (agrégation par commune : historique feux, surface forestière BD Forêt, CIS proche)
  └── gold_comparaison_territoriale (Loiret vs Centre-Val de Loire vs France entière)
         │
         ▼
[Restitution : Tableau de bord Power BI — SDIS 45 (Été 2027)]