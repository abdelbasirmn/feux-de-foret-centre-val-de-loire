# 03 — Plan d'attribution des deux recommandations

> Les recos ne sont pas encore appliquées : ce fichier **prévoit** comment on saura, après coup, si elles ont marché. Il ne donne pas de résultat. Indicateurs : [02_fiches_indicateurs.md](02_fiches_indicateurs.md). Chiffres : [09_groupes_comparaison.csv](calculs/resultats/09_groupes_comparaison.csv).

## 1. Ce qu'on veut attribuer

| | Reco avant l'été (O1) | Reco été (O2) |
|---|---|---|
| Action | 1 CCF (4 volontaires) patrouille hors saison les jours où l'IFM prévu est ≥ 11,2, surtout dans les 5 communes de la forêt d'Orléans | 2 équipes prépositionnées dans les 121 communes ≥ 500 ha de forêt les jours de niveau 2 Météo des forêts |
| Indicateur suivi | K1, surface par feu (3,4 ha) | K3, surface par feu (11,0 ha) |
| Variation attendue | −25 % → 2,5 ha | −25 % → 8,2 ha |
| Garde-fous | K2, K5, K6 | K4, K5, K6 |
| Période avant / après | 2006-2025 (15 saisons) / 2027-2031 | 2006-2025 / 2027-2029 |

## 2. Ce qui pourrait expliquer une baisse, à part la reco

| Explication | Ce qu'on verrait si elle était vraie | Comment la vérifier |
|---|---|---|
| **La reco a marché** (équipe sur place, attaque plus rapide) | La surface par feu baisse dans le groupe « traité », pas dans le groupe témoin. | Différence des différences (§4). |
| **La météo** (printemps ou été plus humide) | La surface par feu baisse aussi dans le groupe témoin ; peu de jours d'alerte (K5 bas). | Même calcul sur le témoin ; comparer les jours d'alerte à l'historique (19,5 j et 28,2 j). |
| **Pas de grand feu cette fois-ci, par hasard** | Baisse portée par l'absence d'un seul grand feu. | Relire K1 et K3 sans les feux de plus de 100 ha. |
| **Un changement de mesure** (saisie BDIFF, formulaire, carte Météo des forêts) | Rupture dans les champs BDIFF, moins de petits feux saisis. | Contrôle des notes BDIFF ; échantillon de feux relu avec le SDIS. |

Rappel : la reco commence en 2027 et la surface baisse ensuite, ça ne prouve pas que la reco en est la cause.

## 3. Groupes de comparaison (choisis avant de voir les résultats)

**Reco avant l'été**
- **Témoin interne** : feux hors saison partis les jours où l'IFM est **sous 11,2**. Pas de patrouille ces jours-là, même saison, même département, même saisie. Départ mesuré : 17 feux, **3,8 ha/feu** (groupe traité : 24 feux, 3,4 ha/feu).
- **Témoin externe** : les 5 autres départements du Centre-Val de Loire, sans patrouille hors saison, mêmes jours IFM ≥ 11,2. À mesurer (objectif O4, export BDIFF régional).

**Reco été**
- **Témoin interne** : feux d'été partis les jours de niveau 2 **hors** des 121 communes. Même météo, pas d'équipe prépositionnée. Départ mesuré : 18 feux, **12,2 ha/feu** (groupe traité : 73 feux, 11,0 ha/feu).
- **Témoin externe** : les 5 autres départements du Centre-Val de Loire, jours de niveau 2.

**Ce qui empêche une comparaison parfaite** : les jours sous 11,2 sont moins secs (les feux y sont différents) ; les communes hors zone ont moins de forêt ; les autres départements ont d'autres forêts (Sologne) et d'autres pratiques de saisie. C'est pour ça qu'on compare des **évolutions** (avant / après), pas des niveaux.

## 4. Règle de lecture (fixée à l'avance)

- **Effet** = (traité après − traité avant) − (témoin après − témoin avant), en ha par feu.
- **On conclut que la reco marche** si l'effet est négatif, si le groupe traité a au moins **10 feux** sur la période après, et si le résultat tient quand on retire les feux de plus de 100 ha.
- **On ne conclut pas** si le seuil de 10 feux n'est pas atteint, si le témoin bouge autant que le traité, ou si les saisons après sont plus sèches ou plus humides que toutes celles de 2006-2025.
- **On arrête la reco** si, après la période, l'effet est nul ou positif dans les deux témoins.

## 5. Limites

- Le bruit est plus grand que l'écart visé (fiches K1 et K3). Sans groupe témoin, on ne pourra rien dire.
- Avant l'été, il faut **5 saisons** pour réunir une dizaine de feux dans le périmètre.
- Un feu évité ne laisse aucune trace : la surface par feu sous-estime l'effet de la patrouille.
- Si les autres départements adoptent la même règle, le témoin externe disparaît : il reste le témoin interne.
