# Fiche d'identité de la source — BDIFF

**Base de Données sur les Incendies de Forêts en France**

| Rubrique | Valeur |
| --- | --- |
| Propriétaire et système | Application nationale BDIFF accessible sur le [portail du ministère de l’Agriculture](https://bdiff.agriculture.gouv.fr/). L’IGN est indiqué comme producteur sur le [catalogue data.gouv.fr](https://www.data.gouv.fr/datasets/base-de-donnees-sur-les-incendies-de-forets-en-france-bdiff). |
| Mode d'accès et format | La [recherche BDIFF](https://bdiff.agriculture.gouv.fr/incendies) permet de filtrer les incendies. Le téléchargement de la sélection fournit une archive ZIP contenant un CSV et des PDF explicatifs. [Aide du portail](https://bdiff.agriculture.gouv.fr/aide/recherche) |
| Grain (une ligne = ?) | Une ligne correspond à un incendie recensé, avec notamment la commune où le feu s'est déclaré. |
| Emprise géographique | Toute la France, y compris la Corse et les départements d'outre-mer. Pour notre projet, on s'intéresse au Centre-Val de Loire et plus particulièrement au Loiret. |
| Période réellement couverte par les données | Historique national à partir de 2006 et à partir de 1973 pour certains départements méditerranéens. Le [catalogue](https://www.data.gouv.fr/datasets/base-de-donnees-sur-les-incendies-de-forets-en-france-bdiff) affiche 2006–2022 dans ses métadonnées. Le [portail de recherche](https://bdiff.agriculture.gouv.fr/incendies) indique que 2026 est en cours de saisie. Voir ci-dessous les périodes des extraits du projet. |
| Date de dernière mise à jour affichée sur la fiche | 13/12/2025 sur le [catalogue data.gouv.fr](https://www.data.gouv.fr/datasets/base-de-donnees-sur-les-incendies-de-forets-en-france-bdiff). |
| Fréquence de mise à jour | Campagnes annuelles avec publication après validation. [Généralités BDIFF](https://bdiff.agriculture.gouv.fr/aide/generalites) |
| Volumétrie | Extrait Centre-Val de Loire 2025 : nombre de lignes avant filtrage à confirmer. Export du pipeline (Loiret, type F, 2015–2025) : 135 feux enregistrés, dont 9 en 2025 pour 167,912 ha. |
| Clés disponibles | Le pipeline contrôle que la clé composite `(Année, Numéro)` est renseignée et unique avant l’agrégation des feux du Loiret en 2025. Le code INSEE identifie la commune, le département filtre le 45 et la date de première alerte sert au rapprochement journalier avec la météo. |
| Données personnelles | Je n'ai pas identifié de données nominatives dans les informations publiques consultées. |
| Licence | Licence Ouverte / Open Licence version 2.0 selon le [catalogue data.gouv.fr](https://www.data.gouv.fr/datasets/base-de-donnees-sur-les-incendies-de-forets-en-france-bdiff). |
| Questions de mon analyse auxquelles elle pourrait répondre | Cette source pourrait m'aider à savoir dans quelles zones du Loiret il y a eu le plus de départs de feu, mais aussi à identifier les périodes de l'année où ils sont les plus fréquents. Elle permettrait également de voir les zones où les incendies ont causé le plus de dégâts en termes de surfaces brûlées et d'analyser les principales causes lorsqu'elles sont renseignées. En la croisant avec les données météorologiques, on pourrait aussi étudier si les départs de feu sont plus fréquents lorsque le niveau de danger est élevé. |

## Provenance des extraits

- **Extrait exploratoire Centre-Val de Loire 2025.** Ange confirme avoir téléchargé et consulté cet extrait. Le nom exact du CSV et le nombre de lignes de données avant filtrage sur le Loiret restent à confirmer. [Retour d’Ange dans le ticket #13](https://github.com/abdelbasirmn/feux-de-foret-centre-val-de-loire/issues/13#issuecomment-7097794654)
- **Export Loiret utilisé par le pipeline.** `data/brutes/bdiff/Incendies.csv`, téléchargé depuis le portail BDIFF, avec les filtres département 45, type de feu F et date de première alerte du 1er janvier 2015 au 31 décembre 2025. Empreinte MD5 consignée : `f0b99e5f6aab9843a6fb20491ad4640d`. La date d’extraction du fichier utilisé n’est pas renseignée. Ange indique que les 135 lignes correspondent à l’extraction du 28 novembre 2026 sur la même période et que le bilan 2025 a été recoupé avec le portail le 29 novembre 2026. [Justificatifs documentés dans le pipeline](https://github.com/abdelbasirmn/feux-de-foret-centre-val-de-loire/blob/68ec7c4fb8356cab5492967f7bfe6956f3ce6be4/docs/pipeline/LISEZMOI-ticket-33.md)

**Couverture retenue et période de la table.** Le pipeline retient une couverture BDIFF du 1er janvier au 31 décembre 2025 pour le Loiret (45), type F. La table issue du croisement avec la Météo des forêts contient 120 dates de validité J1, du 4 juin au 1er octobre 2025 inclus. Ces 120 lignes correspondent à des jours, tandis que le CSV BDIFF contient une ligne par incendie enregistré. [Périmètre et résultat de la relance](https://github.com/abdelbasirmn/feux-de-foret-centre-val-de-loire/blob/68ec7c4fb8356cab5492967f7bfe6956f3ce6be4/docs/pipeline/LISEZMOI-ticket-33.md)

## Limites identifiées

- Les données publiques sont diffusées à l’échelle de la commune. Pour ces extraits, le code INSEE rattache le feu à une commune. Il ne permet ni de situer précisément le départ de feu dans la commune, ni de déterminer le contour de la surface brûlée. [Portail BDIFF](https://bdiff.agriculture.gouv.fr/)
- Tous les incendies ne sont pas forcément recensés de la même manière selon les départements et les années.
- Le portail signale des imprécisions et une exhaustivité variable, en particulier avant 2020 hors aire méditerranéenne. [Généralités BDIFF](https://bdiff.agriculture.gouv.fr/aide/generalites)
- Les causes des départs de feu ne sont pas toujours renseignées.
- Les données de l'année en cours ne sont pas encore disponibles.
- Cette source ne permet pas à elle seule de savoir si les moyens humains et matériels disponibles sont suffisants dans les différentes zones du Loiret.

## Conclusion

Je pense que BDIFF est l'une des sources principales à retenir pour notre projet, car elle nous permet d'avoir un historique des incendies, de savoir où et quand ils ont eu lieu, mais aussi de connaître les surfaces brûlées et certaines causes des départs de feu.

En la croisant avec d'autres sources, notamment les données météorologiques et celles concernant les moyens disponibles, on pourrait mieux identifier les zones et les périodes où il faudrait renforcer le dispositif.
