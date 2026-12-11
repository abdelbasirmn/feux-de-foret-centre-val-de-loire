# 06 — Glossaire du dossier KPI

Tous les mots utilisés dans les fichiers 01 à 05, au même endroit. Pour chaque terme : ce qu'il veut dire, d'où il vient, son unité ou son grain, et la règle retenue dans ce dossier.

Les définitions des sources de données reprennent le glossaire de l'équipe tenu par Thanael Barthelemy (`docs/glossaire/glossaire.md`, branche `TEMPLATE_BARTHELEMY_Thanael`, version du 11/12/2026), résumées ici pour que le dossier se lise seul. Les termes propres aux recommandations sont aussi repris dans [05_decisions_catalogue.md](05_decisions_catalogue.md), partie C.

## A. Sources et données

| Terme | Définition | Source / colonnes | Unité ou grain | Règle retenue dans ce dossier |
|---|---|---|---|---|
| **BDIFF** | Base nationale officielle des incendies de forêt et de végétation : date d'alerte, commune, surface brûlée. | bdiff.agriculture.gouv.fr ; table `gold_feux_loiret.csv` (`cle_feu`, `code_insee`, `date_alerte`, `surface_ha`) | 1 feu (`Année × Numéro`) | 163 feux du Loiret, 1 229,2 ha, saisons 2006-2025 couvertes. |
| **Surface parcourue** | Toute la surface brûlée par un feu (forêt, herbe, friches, champs). | BDIFF, `Surface parcourue (m2)` → `surface_ha` | m² dans BDIFF, ha dans le dossier (1 ha = 10 000 m²) | Seule surface utilisée pour les KPI (la surface forêt vaut 0 pour une partie des feux). |
| **Saison couverte** | Année pour laquelle BDIFF contient au moins un feu du Loiret. | `gold_ifm_jour_loiret.csv`, `couverture_bdiff_confirmee` | année | 2007, 2008, 2012, 2013 et 2024 n'ont aucune ligne : exclues, jamais comptées comme « zéro feu » (décision D2). Il reste 15 saisons. |
| **IFM / FWI** (Indice Forêt Météo / Fire Weather Index) | Indice météo international qui dit à quel point un feu peut démarrer et se propager, calculé à partir de la pluie, de la température, de l'humidité et du vent. | Copernicus CEMS / EFFIS (ERA5), 20 points de grille de 0,25° sur le Loiret | nombre ≥ 0, sans unité | Le dossier utilise `ifm_moyen` : la moyenne des points du Loiret pour un jour (1 ligne = 1 jour, 2006-2025). |
| **Classes EFFIS** | Bornes européennes qui découpent l'IFM en niveaux de danger. | Documentation EFFIS | seuils d'IFM | Deux bornes fixées avant les calculs (D4) : **11,2** (début de « modéré ») pour avant l'été, **21,3** (début de « élevé ») pour l'été. |
| **Météo des forêts** | Bulletin quotidien de Météo-France qui donne, par département, un niveau de danger feux de 1 (faible) à 4 (très élevé) pour demain (J1) et après-demain (J2). | Météo-France open data, colonnes `niveau_j1`, `niveau_j2` | département × jour | Publié seulement l'été et depuis juin 2024. Pour rejouer 2006-2025, le niveau 2 est remplacé par IFM ≥ 21,3 (D3). |
| **Date de validité (J1)** | Jour pour lequel une prévision Météo des forêts est valable, et non jour de publication du bulletin. | Météo des forêts, `date` + 1 jour | jour | Les feux sont toujours reliés au jour de validité. |
| **BD Forêt® V2** | Carte de l'IGN des forêts (où elles sont, quelles essences). | IGN ; surface de forêt par commune dans `foret_communes_45.csv` (`code_insee`, `foret_ha`) | commune (ha de forêt) | Sert à définir la zone d'été : communes avec au moins 500 ha de forêt (D5). |
| **Code INSEE** | Numéro officiel à 5 chiffres d'une commune (ex. 45234 Orléans). | INSEE / IGN ADMIN EXPRESS, `code_insee` | commune | Clé qui relie BDIFF à BD Forêt. Deux communes fusionnées sont rattachées à leur commune nouvelle : 45192 → 45191 et 45267 → 45051 (D6). |
| **Grain** | Ce que représente une ligne d'une table. | Toutes les tables | — | `gold_feux_loiret` = 1 feu ; `gold_ifm_jour_loiret` = 1 jour ; `foret_communes_45` = 1 commune. Une jointure ne doit jamais dupliquer de lignes. |
| **Pipeline médaillon** | Chaîne de traitement en trois couches : Bronze (données brutes), Silver (nettoyées), Gold (tables prêtes à l'analyse). | `scripts/pipeline_medaillon.py`, DuckDB | — | Les entrées du dossier sont des tables Gold, copiées dans `calculs/entrees/` (MD5 dans le README). |
| **Lignée** | Chemin d'un chiffre depuis la source jusqu'au résultat. | — | — | Pour chaque KPI : source → pipeline → `calculer_kpi.py` → fichier de `calculs/resultats/` (catalogue, fichier 05). |

## B. Méthode KPI (vocabulaire du cours)

| Terme | Ce que ça veut dire dans ce dossier |
|---|---|
| **Diagnostic** | Analyse de la situation avant de fixer des objectifs : ce qui est mesuré, supposé ou inconnu (fichier 01). |
| **Objectif SMART** | Objectif Spécifique, Mesurable, Atteignable, Réaliste et Temporel : un point de départ mesuré, une cible, un délai (O1 à O4). |
| **KPI** | Indicateur clé qui dit si un objectif est atteint (K1 à K7). |
| **Indicateur principal** | Celui qui mesure l'objectif : ici la **surface par feu** (D7). |
| **Garde-fou** | Indicateur qui surveille un effet indésirable du principal : coût (K5), alertes sans feu (K6). |
| **RACER** | Grille de qualité d'un indicateur : Relevant (pertinent), Accepted (accepté), Credible (crédible), Easy (facile à produire), Robust (robuste face au bruit et au détournement). |
| **Détournement** | Façon de faire bouger l'indicateur sans améliorer la réalité (ex. ne plus saisir les petits feux). |
| **Référence** | Valeur de départ, mesurée sur 2006-2025. |
| **Cible** | Valeur visée à la fin du délai. Ce n'est pas le seuil d'alerte. |
| **Bruit** | Écart habituel de l'indicateur d'une fenêtre de 3 saisons à l'autre sur 2006-2025, sans aucune action. |
| **Seuil d'alerte** | Valeur au-delà du bruit qui déclenche une décision écrite. |
| **Plan de mesure** | Pour chaque KPI : grain et fréquence, source et champs, propriétaire du calcul (rubriques 4, 5 et 9 des fiches du fichier 02). |
| **Attribution** | Méthode pour dire si un changement vient de la recommandation et pas du hasard ou de la météo (fichier 03). |
| **Témoin** | Groupe de feux sans la recommandation (autres jours, autres communes, autres départements), choisi avant de voir les résultats. |
| **Pre-mortem** | Exercice qui imagine que la décision a échoué dans 3 ans et cherche pourquoi, pour prévoir un garde-fou à chaque cause. |
| **ROI** | Retour sur investissement : bénéfice (hectares évités × valeur d'un hectare) comparé au coût (jours d'équipe × 300 €). |
| **Scénarios** | Trois hypothèses de résultat (prudent, central, optimiste) pour le ROI (fichier 04). |
| **Point mort** | Part des hectares couverts qu'il faut éviter pour que le bénéfice égale le coût. |
| **Hypothèse critique** | L'hypothèse qui, si elle est fausse, change la décision (fichier 04). |

## C. Termes des deux recommandations

| Terme | Définition |
|---|---|
| **Avant l'été / hors saison** | Avant le 4 juin ou après le 1er octobre, quand Météo des forêts ne publie pas de niveau. |
| **Été** | Du 4 juin au 1er octobre, période où Météo des forêts publie un niveau. |
| **Jour de patrouille / jour d'alerte** | Jour où l'IFM moyen du Loiret atteint le seuil : 11,2 avant l'été, 21,3 l'été (niveau 2 en réel). |
| **Zone d'été** | Les 121 communes du Loiret avec au moins 500 ha de forêt (BD Forêt). |
| **Feu couvert** | Feu parti un jour d'alerte (et, l'été, dans la zone). Cela ne veut pas dire qu'il aurait été évité. |
| **Grand feu** | Feu de 10 ha ou plus (24 feux, 82 % des hectares). |
| **Surface par feu** | Hectares brûlés divisés par le nombre de feux, en ha/feu. KPI principal (K1, K3). |
