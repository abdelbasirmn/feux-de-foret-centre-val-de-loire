# Glossaire — Centre-Val de Loire

## ADMIN EXPRESS & Code INSEE

- **Définition**:

    ***ADMIN EXPRESS** est la carte officielle de l'IGN avec les limites des communes et départements. Le **Code INSEE** est le numéro officiel à 5 chiffres de chaque commune (ex. **45234** pour Orléans).*

- **Sources et colonnes** :

    - *IGN Géoplateforme (ADMIN EXPRESS V4.0)* et **Admin_forêt_donnees_carte_loiret.xlsx** (**INSEE_COM**, **NOM**, **POPULATION**, **SUPERFICIE**).

- **Divergences :** Le téléchargement WFS découpe **287** communes dans le contour du Loiret contre **325** communes dans le fichier Excel de référence (toutes les **90** communes avec feu dans **BDIFF** sont bien reconnues).
- **Règle retenue :** On utilise le **Code INSEE** pour relier les feux **BDIFF** aux communes, en notant cet écart **287** vs **325** dans le rapport qualité (**rapport_qualite_v3.md**, **RQ-01** et **RQ-05**).
- **Unité ou granularité** : *1 commune (**Code INSEE**)*
- **Statut :** proposé
- **Origine de la définition** : *Documentation IGN / INSEE et **fiche-admin-express.md**.*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## BD Forêt® V2

- **Définition**:

    *Carte de l'IGN qui montre où sont les forêts et quelles espèces d'arbres s'y trouvent (pour séparer les pins/résineux qui brûlent facilement des feuillus moins sensibles).*

- **Sources et colonnes** :

    - *IGN Géoplateforme (WFS)* et **BDFORET_données.csv** (**ID**, **CODE_TFV**, **TFV**, **ESSENCE**).

- **Divergences :** Le fichier CSV n'a pas les tracés sur carte, et lors de la récupération WFS il a fallu réparer **198** polygones abîmés (**97,6 %** des **21 119** zones du Loiret sont bien reliées au CSV).
- **Règle retenue :** On garde les **21 119** zones réparées en **EPSG:2154** pour repérer les communes les plus boisées et inflammables (**rapport_qualite_v3.md**, **RQ-05**).
- **Unité ou granularité** : *1 zone de forêt (**ID**)*
- **Statut :** proposé
- **Origine de la définition** : *Documentation IGN BD Forêt® V2 et **fiche-bd-foret.md**.*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## BD TOPO® IGN & CIS (Centre d'Incendie et de Secours)

- **Définition**:

    ***BD TOPO®** est la carte IGN des équipements et du terrain. On s'en sert pour placer les **74** **CIS** (les casernes de pompiers du Loiret) ainsi que les lacs, étangs et rivières.*

- **Sources et colonnes** :

    - *IGN Géoplateforme (WFS BD TOPO®)*, enregistré dans **data/clean/bdtopo_hydro_45.gpkg** (**EPSG:2154**).

- **Divergences :** On a la position des **74** casernes sur la carte, mais aucune info sur le nombre de pompiers, les camions disponibles ni les bornes incendie (PEI). Les routes ont été mises de côté.
- **Règle retenue :** On garde les **74** casernes et les points d'eau naturels comme repères sur la carte (**inventaire_2.md**, **rapport_qualite_v3.md**).
- **Unité ou granularité** : *1 équipement ou point d'eau sur la carte*
- **Statut :** proposé
- **Origine de la définition** : *Documentation IGN BD TOPO® et **fiche_ign_bd_topo.md**.*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## BDIFF (Base de Données des Incendies de Forêt en France)

- **Définition**:

    *La base nationale officielle qui enregistre tous les feux de forêt et de végétation en France (**163** feux dans le Loiret sur **137** jours distincts et **90** communes entre **2006** et **2025**), avec la date d'alerte, la commune et la surface brûlée.*

- **Sources et colonnes** :

    - *Portail BDIFF (**bdiff.agriculture.gouv.fr**)* : **Incendies_france entiere_2006-2015.csv** et **2016-2025.csv** (**Année**, **Numéro**, **Département**, **Code INSEE**, **Nom de la commune**, **Date de première alerte**, **Surface parcourue (m2)**, **Surface forêt (m2)**, **Nature**).

- **Divergences :** On n'a pas le point GPS exact du feu (juste le code de la commune), la cause du feu (**Nature**) est vide dans **82,96 %** des cas dans le Loiret, et les catégories de surfaces changent à partir de 2023.
- **Règle retenue :** On garde les **163** feux du Loiret (**2006–2025**), on utilise uniquement **Surface parcourue (m2)** et **Surface forêt (m2)** qui sont propres sur 20 ans, et on ne fait pas de statistiques sur les causes (**rapport_qualite_v3.md**, **RQ-01** à **RQ-03**).
- **Unité ou granularité** : *1 incendie recensé (**Année × Numéro × Département**)*
- **Statut :** proposé
- **Origine de la définition** : *Notice BDIFF (**Définitions.pdf**) et **rapport_qualite_v3.md**.*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## Carroyage DFCI (2 × 2 km)

- **Définition**:

    *Quadrillage en carrés de **2 km × 2 km** (**1 866** carrés entiers sur le Loiret) utilisé sur le terrain par les pompiers (Défense des Forêts Contre l'Incendie) pour se repérer et coordonner les secours.*

- **Sources et colonnes** :

    - *Fichiers DFCI* (**CARRO_DFCI_2X2_L93.shp** et **carroyage_dfci_loiret.xlsx**).

- **Divergences :** Comme **BDIFF** donne seulement le nom de la commune et pas l'endroit exact du feu, on ne peut pas savoir dans quel carré de 2 km le feu a démarré sans deviner.
- **Règle retenue :** On garde le quadrillage dans notre base carte de référence pour le repérage spatial fin, mais on ne répartit pas les feux **BDIFF** par carré DFCI (**inventaire_2.md**, **matrice.md**).
- **Unité ou granularité** : *1 carré de **2 km × 2 km***
- **Statut :** proposé
- **Origine de la définition** : *Documentation DFCI et **fiche-carroyage-dfci-2km.md**.*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## Centroïde communal

- **Définition**:

    *Le point situé exactement au centre géométrique (le centre de gravité) du territoire administratif d'une commune, calculé en mètres (**EPSG:2154**).*

- **Sources et colonnes** :

    - *Couche **communes_45*** dans **data/clean/bdtopo_hydro_45.gpkg** (**Code INSEE**, **geometry**).

- **Divergences :** Sur une grande commune, le centre administratif tombe souvent dans le bourg ou les champs, loin des massifs boisés où les feux démarrent réellement.
- **Règle retenue :** On ne l'utilise qu'en **point de secours** lorsqu'une commune n'a aucune surface forestière répertoriée dans **BD Forêt® V2** (priorité donnée au *centroïde forestier*).
- **Unité ou granularité** : *1 point géographique par commune (**lat_commune**, **lon_commune**)*
- **Statut :** validé
- **Origine de la définition** : *Méthodologie géomatique du pipeline FWI (**audit_qualite_copernicus_fwi_2006_2025.ipynb**).*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## Centroïde forestier

- **Définition**:

    *Le point situé au centre géométrique (centre de gravité) des zones boisées d'une commune. Plutôt que de prendre le centre du village, on place le repère au cœur des forêts de la commune.*

- **Sources et colonnes** :

    - *Intersection géométrique entre **foret_45** (**BD Forêt® V2**) et **communes_45*** dans **data/clean/bdtopo_hydro_45.gpkg** (**Code INSEE**, **geometry**).

- **Divergences :** Toutes les communes du Loiret ne sont pas couvertes par la couche WFS (**287** communes extraites sur **325**), ce qui laisse **14** feux sans centroïde forestier direct.
- **Règle retenue :** C'est notre **point de référence principal** pour relier chaque commune à la case météo Copernicus la plus proche (**149 / 163** feux du Loiret rattachés ainsi, soit **91,4 %**).
- **Unité ou granularité** : *1 point géographique par commune boisée (**lat_commune**, **lon_commune**)*
- **Statut :** validé
- **Origine de la définition** : *Méthodologie géomatique du pipeline FWI (**audit_qualite_copernicus_fwi_2006_2025.ipynb**).*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## Date de validité (J1 / J2)

- **Définition**:

    *Le jour pour lequel la prévision Météo des forêts est valable : **J1** c'est demain (date de sortie du bulletin + 1 jour) et **J2** c'est après-demain (+ 2 jours).*

- **Sources et colonnes** :

    - *Météo des forêts* (**date**, **niveau_j1**, **niveau_j2**) ; *BDIFF* (**Date de première alerte**).

- **Divergences :** La colonne **date** dans les fichiers bruts donne le jour où le bulletin a été publié, pas le jour où le risque s'applique.
- **Règle retenue :** On relie toujours les feux **BDIFF** à la date de validité (**J1** ou **J2**), jamais à la date de publication (**rapport_qualite_v3.md**, règle **RQ-04**).
- **Unité ou granularité** : *jour (**YYYY-MM-DD**)*
- **Statut :** proposé
- **Origine de la définition** : *Wiki Open Data Météo-France et audit qualité (**rapport_qualite_v3.md**).*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## Données climatologiques (stations Météo-France)

- **Définition**:

    *Les relevés météo mesurés chaque jour par les stations Météo-France du Loiret (**70** stations entre **1950** et **2026**).*

- **Sources et colonnes** :

    - *Open Data Météo-France (**meteo.data.gouv.fr**)* : **Q_45_*_RR-T-Vent.csv.gz** et **Q_45_*_autres-parametres.csv.gz** (**NUM_POSTE** numéro de station, **AAAAMMJJ** date, **RR** pluie en mm, **TX** température max en °C, **FFM** vent moyen en m/s, **UN**/**UM** humidité min/moyenne en %).

- **Divergences :** **32** stations sur **70** ont des jours manquants (**78** coupures) et le vent / l'humidité (**FFM**, **UN**, **UM**) ne sont mesurés que sur **5,1 %** des lignes (surtout sur 3 stations complètes : *Amilly*, *Orléans* et *Villemurlin*).
- **Règle retenue :** On utilise la pluie (**RR**, dispo à **100 %**) et les **3** stations complètes pour vérifier la météo réelle au sol en complément du FWI (**rapport_qualite_v3.md**, **RQ-04**).
- **Unité ou granularité** : *1 station (**NUM_POSTE**) × 1 jour (**AAAAMMJJ**)*
- **Statut :** proposé
- **Origine de la définition** : *Fiches descriptives Météo-France (**Q_descriptif_champs_*.csv**) et **rapport_qualite_v3.md**.*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## EPSG:2154 (Lambert-93)

- **Définition**:

    *Le système de coordonnées officiel utilisé pour les cartes en France (en mètres), qui permet de mesurer correctement les surfaces et les distances.*

- **Sources et colonnes** :

    - *Toutes les cartes du projet* (**bdtopo_hydro_45.gpkg**, **ADMIN EXPRESS**, **BD Forêt® V2**, **BD TOPO®**, **Carroyage DFCI**).

- **Divergences :** Les points météo de Copernicus (**latitude**, **longitude**) sont en degrés GPS (**WGS84**).
- **Règle retenue :** On convertit toutes nos cartes en **EPSG:2154** avant de faire des découpages ou des calculs de surface (**rapport_qualite_v3.md**, règle **RQ-05**).
- **Unité ou granularité** : *coordonnées en mètres*
- **Statut :** proposé
- **Origine de la définition** : *Documentation IGN et **rapport_qualite_v3.md**.*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## Feu naissant

- **Définition**:

    *Règle choisie pour le projet : on appelle « feu naissant » un feu maîtrisé avant qu'il ne dépasse **1 hectare** (**10 000 m²**). Au-dessus de **1 ha**, on parle de feu étendu.*

- **Sources et colonnes** :

    - *BDIFF* (**Surface parcourue (m2)**).

- **Divergences :** C'est un seuil pratique qu'on a fixé nous-mêmes pour l'analyse (pas une règle officielle nationale).
- **Règle retenue :** Seuil à **<= 10 000 m²** (**1 ha**) pour voir quelle part des feux est stoppée tôt.
- **Unité ou granularité** : *oui / non par incendie (**<= 1 ha** ou **> 1 ha**)*
- **Statut :** à vérifier *(à valider ensemble pour les graphiques Power BI)*
- **Origine de la définition** : *Cadrage projet (**Fiches_projet_SDIS_Loiret_V0.pdf**).*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## FWI / IFM (Fire Weather Index / Indice Forêt Météo)

- **Définition**:

    *Un indice météo international qui mesure à quel point un feu peut démarrer et se propager vite, calculé à partir de la pluie, de la température, de l'humidité de l'air et du vent.*

- **Sources et colonnes** :

    - *Copernicus CEMS / EFFIS (ERA5)* (**fwinx**, **date**, **latitude**, **longitude** — **20** points de grille sur le Loiret, **7 305** jours continus sur **2006–2025**).

- **Divergences :** Copernicus découpe le danger en 6 niveaux (de *Très faible* **< 5.2** à *Extrême* **>= 50.0**) sur une grille de **0,25°** (~25 × 25 km), alors que *Météo des forêts* utilise 4 niveaux par département.
- **Règle retenue :** On s'en sert pour couvrir les 20 ans d'historique (**2006–2025**, **146 100** observations sur le 45) et tester à partir de quel niveau les feux partent vraiment (**rapport_qualite_v3.md**, Section 2).
- **Unité ou granularité** : *chiffre **>= 0** (sans unité) — 1 point de grille × 1 jour*
- **Statut :** proposé
- **Origine de la définition** : *Documentation Copernicus CEMS / EFFIS et **inventaire_2.md**.*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## **fwi_maille** (FWI localisé à la maille forestière communale)

- **Définition**:

    *La valeur précise de l'indice FWI relevée ce jour-là sur le point de grille Copernicus le plus proche des forêts de la commune touchée (via son **centroïde forestier**).*

- **Sources et colonnes** :

    - *Table jointe **bdiff_fwi_local*** (**lat_grid**, **lon_grid**, **fwi_maille**, **type_centroide**).

- **Divergences :** Une grille Copernicus (**0,25°**) reste plus large qu'une commune (~25 × 25 km), mais elle permet de voir que le risque météo n'est pas le même partout dans le Loiret un même jour (écart moyen de **2,17** points face à la moyenne départementale).
- **Règle retenue :** On associe chaque commune à 1 seule case météo (**11** mailles touchées sur **20** dans le Loiret) pour différencier les secteurs lors d'un épisode (ex. le **11/08/2022** : **64,35** à Cléry-Saint-André contre **50,51** à Sainte-Geneviève-des-Bois) sans dupliquer les feux.
- **Unité ou granularité** : *chiffre **>= 0** — 1 incendie × sa maille Copernicus associée*
- **Statut :** validé
- **Origine de la définition** : *Pipeline FWI × BDIFF (**audit_qualite_copernicus_fwi_2006_2025.ipynb**).*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## **fwi_mean** & **fwi_max** (Agrégats départementaux par jour)

- **Définition**:

    *Deux indicateurs résumant la météo incendie à l'échelle de tout le Loiret pour une journée donnée : **fwi_mean** est la moyenne des **20** points de grille du département, et **fwi_max** est la valeur la plus élevée observée parmi ces **20** points (le secteur le plus exposé du jour).*

- **Sources et colonnes** :

    - *Table journalière **df_fwi_loiret_jour*** (**date**, **fwi_mean**, **fwi_max**, **fwi_min**).

- **Divergences :** **fwi_mean** lisse les écarts entre le nord agricole (Beauce) et le sud boisé (Sologne), tandis que **fwi_max** reflète uniquement le pic local le plus critique du département.
- **Règle retenue :** On utilise **fwi_mean** et **fwi_max** sur les **7 305** jours du calendrier (**2006–2025**) pour comparer les **7 168** jours sans feu (**fwi_mean = 5,65**) aux **137** jours avec feu (**fwi_mean = 23,96**).
- **Unité ou granularité** : *chiffre **>= 0** — 1 département (**45**) × 1 jour (**date**)*
- **Statut :** validé
- **Origine de la définition** : *Pipeline FWI × BDIFF (**audit_qualite_copernicus_fwi_2006_2025.ipynb**).*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## Grain (granularité)

- **Définition**:

    *Ce que représente exactement une ligne dans un tableau (par exemple : 1 feu dans BDIFF, ou 1 département sur 1 jour dans Météo des forêts).*

- **Sources et colonnes** :

    - *Toutes les tables du projet* : **1 incendie** (**BDIFF**), **1 département × 1 jour** (**Météo des forêts**), **1 station × 1 jour** (**Climatologie**), **1 point de grille × 1 jour** (**Copernicus FWI**), **1 commune** (**ADMIN EXPRESS**).

- **Divergences :** Il ne faut pas confondre ce que représente la ligne (le grain) avec les colonnes qui la décrivent (la surface du feu ou le niveau d'alerte).
- **Règle retenue :** Toujours vérifier qu'on n'a pas de doublon sur la clé de la ligne et que les jointures ne multiplient pas les lignes (**rapport_qualite_v3.md**, règle **RQ-02**).
- **Unité ou granularité** : *règle de base sur chaque tableau*
- **Statut :** proposé
- **Origine de la définition** : *Organisation des données du projet et fiches sources.*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## Indice de danger intégré

- **Définition**:

    *Indicateur calculé par Météo-France pour évaluer le danger météorologique d'éclosion, la vitesse de propagation et l'intensité potentielle d'un feu de forêt. Il combine l'Indice Forêt Météo (IFM : température, humidité de l'air, vitesse du vent, précipitations) avec l'état de sécheresse de la végétation et les relevés de terrain de l'Office national des forêts (ONF).*

- **Sources et colonnes** :

    - *https://confluence-meteofrance.atlassian.net/wiki/spaces/OpenDataMeteoFrance/pages/874741792/Donn+es+expertis+es#%F0%9F%8C%B3-M%C3%A9t%C3%A9o-des-for%C3%AAts*

- **Divergences :** Aucune.
- **Règle retenue :** On le garde juste pour comprendre comment fonctionnent les niveaux de *Météo des forêts*. Comme on n'a pas l'historique avant 2024, on utilise le FWI de Copernicus sur 2006–2025.
- **Unité ou granularité** : *département, jour*
- **Statut :** proposé
- **Origine de la définition** : *Documentation officielle Météo-France (La Météo des forêts — Qu'est-ce que l'Indice de danger intégré de Météo-France ?, PDF p. 3).*
- **Ajouté par :** Thanael Barthelemy, 2026-11-17

---

## Météo des forêts

- **Définition**:

    *La Météo des forêts indique les départements dans lesquelles les conditions météorologiques peuvent aggraver le risque de feux de forêts et de végétation*.

    *La Météo des forêts est conçue pour informer et sensibiliser le public au risque de feux de forêts et de végétation. Elle doit permettre à chacun d’adopter les bons réflexes au quotidien pour éviter les départs de feux.*

- **Sources et colonnes** :

    *https://static.data.gouv.fr/resources/archives-de-la-meteo-des-forets/20260909-143937/donnees-expertisees-presentation-meteodesforets-20260909.pdf* 

    *https://confluence-meteofrance.atlassian.net/wiki/spaces/OpenDataMeteoFrance/pages/874741792/Donn+es+expertis+es#%F0%9F%8C%B3-M%C3%A9t%C3%A9o-des-for%C3%AAts*

    Colonnes : **date**, **num_dep**, **niveau_j1**, **niveau_j2**, **nom_dep** (ou **dep_nom** selon le fichier).

- **Divergences :** La colonne du département change de nom selon l'année (**nom_dep** en 2024/2026 et **dep_nom** en 2025) et les codes de 1 à 9 n'ont pas de zéro devant. En plus, ces bulletins n'existent que depuis juin 2024.
- **Règle retenue :** On met tous les numéros de département sur 2 chiffres (**45**), on uniformise le nom de la colonne, et on utilise ces données surtout pour comparer 2024–2026 (**rapport_qualite_v3.md**, règle **RQ-04**).
- **Unité ou granularité** : *département, jour*
- **Exemple :**

| date | num_dep | niveau_j1 | niveau_j2 | nom_dep |
| :--- | :--- | :--- | :--- | :--- |
| 2026-06-18T14:50:04Z | 45 | 3 | 2 | Loiret |

    Avec **niveau_j1** et **niveau_j2** : niveau de risque de 1 à 4 (**1 = Faible**, **2 = Modéré**, **3 = Élevé**, **4 = Très élevé**) pour demain (**J1**) et après-demain (**J2**).

- **Statut :** proposé
- **Origine de la définition** : *Documentation officielle Météo-France (La Météo des forêts — Qu’est-ce que la Météo des forêts?, PDF p. 1) et wiki Open Data Météo-France.*
- **Ajouté par :** Thanael Barthelemy, 2026-11-17

---

## Moyenne glissante (**7 j** / **14 j** — **fwi_mean_7j**, **fwi_max_7j**, **fwi_mean_14j**)

- **Définition**:

    *La moyenne (ou le maximum) de l'indice FWI calculée sur les **7** ou **14** derniers jours d'affilée (**rolling(window=7)**). Au lieu de regarder uniquement la météo du jour même, elle mesure si la forêt s'est desséchée progressivement pendant toute la semaine ou la quinzaine précédente.*

- **Sources et colonnes** :

    - *Table journalière **df_fwi_jour*** (**fwi_mean_7j**, **fwi_max_7j**, **fwi_mean_14j**).

- **Divergences :** Sur les tout premiers jours de janvier 2006 (début de l'historique), la fenêtre démarre avec les jours disponibles (**min_periods=1**).
- **Règle retenue :** On l'utilise pour repérer les vagues de sécheresse cumulée : en moyenne, **fwi_mean_7j** vaut ****19,93**** les jours où un feu éclate contre ****5,73**** les jours sans feu.
- **Unité ou granularité** : *chiffre **>= 0** — fenêtre glissante de **7** ou **14** jours calendaires*
- **Statut :** validé
- **Origine de la définition** : *Pipeline FWI × BDIFF (**audit_qualite_copernicus_fwi_2006_2025.ipynb**).*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## Repli départemental (**repli_departemental**)

- **Définition**:

    *Règle de secours qui attribue la moyenne du département (**fwi_mean**) aux quelques communes absentes de notre carte WFS partielle (**287** communes extraites sur **325**), afin qu'aucun incendie ne soit perdu ou laissé vide (**NaN**).*

- **Sources et colonnes** :

    - *Table **bdiff_fwi_local*** (**type_centroide = 'repli_departemental (commune hors WFS 287)'**, **fwi_maille**).

- **Divergences :** Pour ces communes (comme *Manchecourt* ou *Triguères*), on perd la nuance locale entre mailles météo et on applique la valeur moyenne du Loiret.
- **Règle retenue :** Appliquée uniquement aux ****14** feux sur **163** (**8,6 %**)** concernés et clairement étiquetée dans la colonne **type_centroide**, ce qui garantit ****100 %** d'appariement (**163 / 163**)**.
- **Unité ou granularité** : *1 incendie concerné (**Code INSEE** hors couche WFS 287)*
- **Statut :** validé
- **Origine de la définition** : *Pipeline FWI × BDIFF (**audit_qualite_copernicus_fwi_2006_2025.ipynb**).*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09

---

## Surface parcourue (m2) et Surface forêt (m2)

- **Définition**:

    *La **Surface parcourue (m2)** est toute la surface brûlée par le feu (forêt, herbe, champs, friches). La **Surface forêt (m2)** ne compte que la partie brûlée en forêt au sens strict (arbres > 5 m sur au moins 0,5 ha).*

- **Sources et colonnes** :

    - *BDIFF* (**Surface parcourue (m2)**, **Surface forêt (m2)**).

- **Divergences :** Dans le Loiret, **38** feux ont **Surface forêt (m2) = 0** alors qu'ils ont bien brûlé de la végétation (**Surface parcourue > 0**).
- **Règle retenue :** On garde tous les feux et on utilise **Surface parcourue (m2)** (convertie en hectares, **1 ha = 10 000 m²**) pour mesurer l'ampleur des feux.
- **Unité ou granularité** : *mètres carrés (**m²**) dans les fichiers bruts, hectares (**ha**) dans les graphiques*
- **Statut :** proposé
- **Origine de la définition** : *Notice BDIFF (**Définitions.pdf**).*
- **Ajouté par :** Thanael Barthelemy, 2026-12-09