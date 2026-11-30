# Ticket #33 — Table jour × Loiret, saison 2025

Le script croise les feux enregistrés dans BDIFF avec les dates de validité J1
de la Météo des forêts pour le Loiret (45). Le niveau J2 reste informatif.

## Relance depuis un clone

Installer pandas puis placer les exports aux emplacements suivants.

- `data/brutes/bdiff/Incendies.csv` — export BDIFF, une ligne par incendie.
- `data/brutes/météo-des-forêts/mdf_2025..csv` — un bulletin par département et par date de publication.

Depuis la racine du dépôt, lancer `python scripts/pipeline_loiret_2025.py`.
La sortie est `resultats/mart_risque_departement_jour_45_2025.csv`.

Par défaut, la couverture BDIFF n'est pas confirmée. Si l'export documente une
période continue, passer `--bdiff-debut AAAA-MM-JJ --bdiff-fin AAAA-MM-JJ
--bdiff-reference "Référence de l’export et du justificatif"` avec les dates
inclusives attestées pour le Loiret. Avant de valider le CSV, consigner ici
l'identifiant ou le lien de l'export exact, sa date d'extraction, ses filtres et
la référence qui établit sa période de couverture. Joindre le bilan de relance
à la PR.

## Règles de calcul

1. Filtrer les feux sur le Loiret en 2025. Arrêter le script si une clé
   `(Année, Numéro)` est manquante ou dupliquée, afin de vérifier l'export avant
   de relancer le traitement.
2. Convertir l'heure de publication des bulletins en heure de Paris. Les niveaux
   J1 et J2 s'appliquent respectivement un et deux jours après la publication.
3. Agréger les feux par date de première alerte avant la jointure avec le
   calendrier J1. Conserver une ligne par date de validité.
4. Renseigner `couverture_bdiff_confirmee`. Si elle vaut `True` et qu'aucun feu
   n'est enregistré, renseigner zéro pour le nombre de feux et la surface.
   Si elle vaut `False` et qu'aucun enregistrement n'existe, laisser
   `nb_feux`, `surface_ha` et `jour_avec_feu` vides. Les événements
   effectivement enregistrés restent visibles quelle que soit la couverture.
5. Calculer le bilan par niveau J1 uniquement sur les dates de couverture
   confirmée, pour les effectifs et leur dénominateur. Vérifier l'unicité des
   dates, la continuité du calendrier, la validité de J1 et la conservation
   des événements et des surfaces avant d'écrire le CSV.

## Export BDIFF utilisé et justification de sa couverture

| Élément | Valeur |
| --- | --- |
| Fichier | `data/brutes/bdiff/Incendies.csv` (MD5 `f0b99e5f6aab9843a6fb20491ad4640d`) |
| Critères d'extraction (en-tête du fichier) | Date de première alerte du 2015-01-01 00:00 au 2025-12-31 23:59, département 45, type de feu F |
| Contenu | 135 feux, clé `(Année, Numéro)` unique ; 9 feux en 2025 pour 167,912 ha |
| Recoupement 1 | Extraction BDIFF du 28/11/2026 (`incendies (3).zip`, 2006–2025, 163 feux) : les 135 lignes 2015–2025 sont identiques ligne à ligne, sans ligne en plus ni en moins |
| Recoupement 2 | Site BDIFF consulté le 29/11/2026 : Loiret 2025 = 9 feux, 167,912 ha, identique à l'export |

**Couverture retenue : du 2025-01-01 au 2025-12-31.** Les critères de l'export couvrent toute l'année 2025, et le total 2025 est identique au site BDIFF consulté le 29/11/2026. Un jour de la période sans feu dans l'export est donc un zéro confirmé à cette date de consultation.
La date d'extraction du fichier utilisé n'est pas inscrite dans le fichier ; le recoupement avec l'extraction du 28/11/2026 et avec le site en tient lieu.

## Relance du 29/11/2026

```
python scripts/pipeline_loiret_2025.py --bdiff-debut 2025-01-01 --bdiff-fin 2025-12-31 --bdiff-reference "Export BDIFF Incendies.csv (dep. 45, type F, alertes 2015-01-01 a 2025-12-31, 135 feux) ; lignes 2025 identiques a l'extraction BDIFF du 28/11/2026 et au total du site consulte le 29/11/2026 (9 feux, 167,912 ha)"
```

Sortie complète : `docs/pipeline/relance_pipeline_loiret_2025.txt`. Résultat : 120 jours (du 04/06 au 01/10/2025), tous à couverture confirmée, 6 jours avec feu, 9 feux, 167,912 ha ; les 8 contrôles sont OK.

| Niveau J1 | Jours | Jours avec feu | Feux |
| ---: | ---: | ---: | ---: |
| 1 | 91 | 0 | 0 |
| 2 | 27 | 5 | 8 |
| 3 | 2 | 1 | 1 |

Les feux sont localisés à la commune et le danger est fourni au niveau
départemental. Une seule saison ne suffit pas à valider un seuil de renfort.
