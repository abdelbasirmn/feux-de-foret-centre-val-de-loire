# Ticket #33 : table jour × Loiret, saison 2025

## Ce qui est livré

| Fichier | Rôle | Où le mettre dans le dépôt |
|---|---|---|
| `scripts/pipeline_loiret_2025.py` | Le script (pandas seulement) | `scripts/pipeline_loiret_2025.py` (nouveau dossier à la racine) |
| `resultats/mart_risque_departement_jour_45_2025.csv` | Le résultat d'exécution (120 lignes) | `resultats/mart_risque_departement_jour_45_2025.csv` |

Le script attend les données brutes ici, comme dans le notebook de Thanael (PR #28) :
- `data/brutes/bdiff/Incendies.csv`
- `data/brutes/météo-des-forêts/mdf_2025..csv`

**Relance depuis un clone** : copier ces deux fichiers à ces emplacements, puis lancer `python scripts/pipeline_loiret_2025.py` depuis la racine du dépôt. Aucun chemin personnel, aucune installation dans le script.

---

## Les trois choix, et pourquoi

**a. Niveau J1 (le lendemain), avec J2 en information.**
Le bulletin publié le jour J à 17 h donne le niveau du lendemain. C'est celui que le SDIS a en main la veille au soir pour décider de renforcer ou non. J2 est une prévision à deux jours, donc moins précise. On la garde dans une colonne, mais on ne s'en sert pas pour décider.

**b. Période : toute la saison couverte par les bulletins, du 04/06 au 01/10/2025.**
- On a vérifié sur le site BDIFF que 2025 contient bien 9 feux pour 167,912 ha, exactement comme notre fichier. Un jour de 2025 sans feu dans BDIFF est donc un vrai « 0 feu observé ».
- On s'arrête là où les bulletins s'arrêtent. Hors saison, il n'y a pas de niveau à comparer.
- 2024 est exclu, car BDIFF ne contient rien pour le Loiret cette année-là : impossible de distinguer « 0 feu » de « non saisi ».

**c. 120 lignes, dont 6 avec au moins un feu.**
120 bulletins publiés en 2025 donnent 120 jours de validité J1. Les 9 feux tombent sur 6 jours seulement, car il y a eu deux feux le 24/06, le 25/06 et le 05/07.

---

## Le script en 4 étapes (pour l'expliquer au prof)

**Étape 1 : charger BDIFF.**
Entrée : 1 ligne = 1 feu. On saute les lignes de résumé en haut du fichier, on garde le Loiret et l'année 2025, on enlève l'heure de la date d'alerte et on convertit la surface en hectares (m² ÷ 10 000).
→ 9 feux, 167,912 ha.

**Étape 2 : charger la Météo des forêts.**
Entrée : 1 ligne = 1 publication × 1 département. On remet le numéro de département sur 2 caractères (« 45 »), on passe l'heure UTC en heure de Paris, puis on garde le jour de publication.
→ 120 bulletins pour le Loiret.

**Étape 3 : construire la table jour × Loiret.**
- Le calendrier, c'est la date de validité J1 (date de publication + 1 jour).
- On ajoute le niveau J2 annoncé l'avant-veille pour ce même jour.
- On **agrège les feux par jour avant la jointure**. Sinon, un jour avec deux feux apparaîtrait deux fois et serait compté double dans l'analyse du seuil.
- Un jour couvert par un bulletin mais sans feu dans BDIFF reçoit 0 feu.

Sortie : 1 ligne = 1 jour × Loiret.

**Étape 4 : contrôles qualité.** Si un seul contrôle échoue, la table n'est pas écrite.

| Contrôle | Résultat |
|---|---|
| Une seule ligne par jour | OK |
| Aucun jour manquant dans le calendrier | OK |
| Niveau J1 renseigné pour chaque jour | OK |
| Niveaux J1 compris entre 1 et 4 | OK |
| Tous les feux 2025 tombent dans la période | OK |
| Nombre de feux conservé (9) | OK |
| Surface conservée (167,912 ha) | OK |

---

## Résultat obtenu (exécuté le 29/11/2026)

| Niveau J1 | Jours | Jours avec feu | Feux |
|---|---|---|---|
| 1 (faible) | 91 | 0 | 0 |
| 2 (modéré) | 27 | 5 | 8 |
| 3 (élevé) | 2 | 1 | 1 |
| 4 (très élevé) | 0 | 0 | 0 |

On retrouve les chiffres de Thanael : 8 feux au niveau 2 et 1 au niveau 3. Les deux travaux se confirment.

**Première lecture pour l'arbitrage 2 (une seule saison, à prendre avec prudence) :**
- Déclencher **dès le niveau 2** : 29 jours mobilisés, qui couvrent les 6 jours avec feu, mais 23 de ces jours n'ont eu aucun feu.
- Déclencher **seulement au niveau 3** : 2 jours mobilisés, mais 1 seul jour avec feu couvert sur 6.

Avec 6 jours de feu sur une seule saison, on ne peut pas fixer un seuil. C'est la remarque 3 du prof, et la suite logique est l'historique via l'IFM Copernicus.

## Limites à dire à l'oral
- Une seule saison, un seul département, 6 jours avec feu.
- Les feux sont localisés à la commune, alors que le niveau de danger est donné pour tout le département.
- « Jour sans feu » veut dire « aucun feu enregistré dans BDIFF à la date de l'extraction » : la base peut encore évoluer.
