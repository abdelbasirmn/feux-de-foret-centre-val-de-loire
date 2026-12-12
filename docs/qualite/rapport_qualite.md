# Profilage et Rapport de Qualité — Région Centre-Val de Loire (Loiret - 45)

## 1. Profilage chiffré des sources communes

### Source 1 : BDIFF — Historique des incendies de forêt (*Incendies.csv*, Loiret 45)
- **Version, volume et période :** Extraction *BDIFF* portant sur les feux de forêt (*Type de feu : F*) du département *45*, couvrant la période demandée du *2015-01-01* au *2025-12-31* (les données 2026 n'étant pas encore consolidées). On recense *135* incendies effectifs entre le *2015-04-10* et le *2025-07-18*, répartis sur 10 années distinctes (aucun feu recensé en 2024, *9* feux en juin–juillet 2025).
- **Unicité et clés :** Le fichier ne contient aucun doublon sur l'identifiant *(Année, Numéro)* et couvre *83* communes du Loiret, toutes reconnues sans erreur dans la liste officielle de l'INSEE (*Code INSEE* allant de *45004* à *45347*).
- **Taux de remplissage :**
  - **Champs complets à 100 % :** Toutes les informations indispensables à notre analyse sont présentes (*Année*, *Numéro*, *Département*, *Code INSEE*, *Nom de la commune*, *Date de première alerte*, *Surface parcourue (m2)* comprise entre *5 m²* et *2 500 000 m²*, *Surface forêt (m2)* comprise entre *0* et *1 200 000 m²*, et *Précision des surfaces*).
  - **Champs incomplets ou vides :** La cause du départ de feu (*Nature*) n'est renseignée que dans *17,04 %* des cas (*112* lignes vides), et la mention *Décès ou bâtiments touchés* dans *11,85 %* des cas (*119* lignes vides). Les colonnes *Surface maquis garrigues (m2)* et *Type de peuplement* sont quant à elles entièrement vides (*0 %*).

### Source 2 : Météo des forêts — Prévision départementale (*mdf_2024..csv* à *mdf_2026..csv*)
- **Versions, volume et période :** Trois extractions annuelles (*mdf_2024..csv* avec *120* bulletins publiés du *2024-06-03* au *2024-09-30*, *mdf_2025..csv* avec *120* bulletins publiés du *2025-06-03* au *2025-09-30*, et *mdf_2026..csv* avec *131* bulletins publiés du *2026-05-28* au *2026-10-05*). L'ensemble regroupe *35 616* lignes sur la France entière, couvrant *371* journées de publication du *2024-06-03* au *2026-10-05* (soit en validité *J1* du *2024-06-04* au *2026-10-06*, uniquement durant la saison estivale).
- **Anomalies repérées lors de l'audit :**
  - **Changement de nom de colonne :** D'une année sur l'autre, le nom du département change de colonne : il apparaît sous *nom_dep* dans deux fichiers (*67,65 %* des lignes) et sous *dep_nom* dans le troisième (*32,35 %* des lignes).
  - **Format du numéro de département :** La colonne *num_dep* affiche *105* codes différents pour *96* départements réels, car le zéro initial devant les départements *1* à *9* a sauté dans l'un des fichiers.
  - **Niveaux de danger :** Les indicateurs *niveau_j1* et *niveau_j2* sont complets à *100 %* et respectent tous l'échelle officielle allant de *1* (Faible) à *4* (Très élevé).

### Test de croisement entre *BDIFF* et *Météo des forêts*
- **Protocole et reproductibilité :** Le test est reproductible via le notebook `scripts_audit_qualite_et_cles.ipynb`. Conformément au modèle cible, on rapproche la *Date de première alerte* (*BDIFF*) de la date de validité à laquelle la prévision s'applique : on teste principalement l'échéance *niveau_j1* (valide le lendemain : *date_validite_j1 = date_publication + 1 jour*), avec un contrôle complémentaire sur *niveau_j2* (valide le surlendemain : *date_validite_j2 = date_publication + 2 jours*).
- **Feux appariés et non appariés sur toute la période 2015–2025 (*135* feux) :**
  - **Feux appariés :** *9* feux (*6,67 %*) retrouvent un bulletin valide (en *J1* comme en *J2*).
  - **Feux non appariés :** *126* feux (*93,33 %*) n'ont pas de bulletin associé, tout simplement parce qu'ils ont eu lieu entre *2015* et *2023*, avant la mise en place de *Météo des forêts*.
- **Sur la période commune 2024–2025 (*9* feux) — recalculé sur la date de validité :**
  - **Appariement :** Tous les incendies du Loiret retrouvent leur bulletin météo sans aucune perte : *9* feux appariés sur *9* (*100 %* de correspondance après remise au format sur 2 chiffres de *num_dep*), et *0* feu non apparié.
  - **Répartition par niveau (sur *date_validite_j1* et *date_validite_j2*) :** *0* feu en niveau *1* (Faible), *8* feux en niveau *2* (Modéré), *1* feu en niveau *3* (Élevé) et *0* feu en niveau *4* (Très élevé).
- **Couverture calendaire (Loiret - 45) :**
  - **Jours couverts sans feu enregistré :** Sur les *371* jours de validité *J1* couverts sur *2024–2026*, *6* jours distincts ont connu un feu et *365* jours sont restés sans feu enregistré (dont *159* jours sans feu si l'on s'arrête au *2025-07-18*, date du dernier feu recensé dans *BDIFF*).
  - **Jours hors couverture :** Sur les *3 753* jours calendaires compris entre le premier feu *BDIFF* (*2015-04-10*) et le dernier (*2025-07-18*), *165* jours sont couverts par une prévision *J1* et *3 588* jours sont hors couverture *Météo des forêts*.

---

## 2. Règles de qualité retenues

| N° | Dimension | Ce que l'on contrôle | Règle à respecter | Seuil d'alerte (et justification) | Action en cas d'erreur |
|---|---|---|---|---|---|
| **RQ-01** | Validité géographique | *Code INSEE* dans *BDIFF* (toutes les lignes du Loiret) | Le code ne doit pas être vide, doit comporter 5 chiffres (en gardant le zéro devant) et exister dans le référentiel officiel INSEE. | *> 0 %* d'erreur (notre audit affiche *0 %* d'erreur sur les *83* communes du Loiret). | **Bloquer** le chargement et écarter la ligne en rejet. |
| **RQ-02** | Vraisemblance des mesures | *Surface parcourue (m2)* dans *BDIFF* (toutes les lignes) | La surface doit être renseignée, strictement supérieure à *0* et inférieure à *50 000 000* (soit 5 000 hectares maximum plausibles dans la région). | *> 1 %* de valeurs vides ou aberrantes (notre audit va de *5 m²* à *2 500 000 m²*, soit *0 %* hors limite). | **Alerter** et isoler les lignes suspectes pour vérification. |
| **RQ-03** | Unicité et format | Couple *(num_dep, date)* et *niveau_j1* dans *Météo des forêts* | Un seul bulletin par département et par jour (après remise sur 2 chiffres du numéro de département), et un *niveau_j1* compris entre *1* et *4*. | *> 0 %* de doublon après correction ou de note hors *{1..4}* (nos *105* codes bruts se ramènent bien à *96* départements sans doublon). | **Bloquer** en cas de doublon ou de niveau invalide. |

---

## 3. Bilan : ce que ces données permettent d'affirmer (et leurs limites)

- **Ce que nous pouvons affirmer avec certitude :**
  - **La carte et l'ampleur des feux (2015–2025) :** Grâce à des codes communes propres à *100 %* et des surfaces systématiquement renseignées, nous pouvons localiser les incendies à l’échelle de la commune pour les *135* feux du Loiret et mesurer leur étendue (jusqu'à *250 hectares* pour le plus grand).
  - **Le lien avec les alertes météo récentes (2024–2025) :** Sur les étés récents, en rapprochant chaque alerte de la date de validité réelle du bulletin (*J1* = lendemain, *J2* = surlendemain), chaque feu recensé dans le département correspond bien à un bulletin *Météo des forêts* valide (*8* en niveau *2* et *1* en niveau *3*).

- **Ce que ces données ne permettent pas de dire :**
  - **L'origine des départs de feu :** Comme la cause (*Nature*) manque dans *82,96 %* des dossiers du Loiret, il serait faux de vouloir chiffrer la part d'accidents ou d'actes malveillants.
  - **La fiabilité des alertes sur dix ans (2015–2023) :** *Météo des forêts* étant un dispositif récent (*93,33 %* des feux historiques sont non appariés), il faudra obligatoirement s'appuyer sur les relevés quotidiens des stations Météo-France pour reconstituer le danger météo sur l'ensemble de la décennie.
  - **Les écarts de risque d'une commune à l'autre :** Le niveau de danger *Météo des forêts* étant publié pour tout le département en bloc, il ne permet pas de distinguer si le risque est plus élevé en forêt d'Orléans qu'en Beauce le même jour.
