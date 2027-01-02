# Contrôle des pénalties des matchs avec formation

Mise à jour : **2 janvier 2027**.

**586 / 586 matchs examinés**, sur toutes les saisons disposant de formations. Chaque match possède désormais une date de contrôle et au moins une source consultée.
582 fiches Transfermarkt rapprochées par date, saison et adversaire ; pour les 4 rencontres absentes de cet index et les 6 fiches sans chronologie, consultation de comptes rendus complémentaires.
**101 pénalties marqués et 23 ratés** recensés sur 114 matchs.
**22 oublis corrigés : 16 marqués et 6 ratés.** Les 5 buts absents du WAC–Zamalek du 24 septembre 2016 ont également été rétablis (Jibor 2, Ondama 2 dont un pénalty, Haddad 1).

**85 matchs nécessitent encore des compléments** : nature de certains buts non renseignée, chronologie absente ou score contradictoire. Le détail et les sources sont consultables sur `/penalties` et dans `data/penalty_audit.json`.
Examiner un compte rendu ne certifie pas son exhaustivité. Les pénalties ratés peuvent être omis même dans une fiche détaillée. Aucun zéro n’a été arbitrairement transformé en absence certifiée.

| Saison | Matchs examinés | Sources à compléter | Pénalties marqués | Pénalties ratés |
|---|---:|---:|---:|---:|
| 2002 | 1 | 0 | 0 | 0 |
| 2011 | 17 | 2 | 3 | 0 |
| 2012/13 | 30 | 20 | 1 | 0 |
| 2013/14 | 30 | 16 | 2 | 2 |
| 2014/15 | 30 | 8 | 2 | 0 |
| 2015/16 | 30 | 11 | 1 | 0 |
| 2016 | 14 | 2 | 5 | 1 |
| 2016/17 | 30 | 7 | 7 | 0 |
| 2017 | 16 | 2 | 1 | 0 |
| 2017/18 | 30 | 1 | 5 | 2 |
| 2018 | 11 | 5 | 0 | 1 |
| 2018/19 | 44 | 1 | 10 | 2 |
| 2019/20 | 42 | 2 | 15 | 3 |
| 2020/21 | 42 | 0 | 8 | 4 |
| 2021/22 | 43 | 4 | 8 | 0 |
| 2022 | 2 | 0 | 0 | 0 |
| 2022/23 | 44 | 1 | 7 | 2 |
| 2023 | 6 | 0 | 1 | 0 |
| 2023/24 | 38 | 1 | 3 | 3 |
| 2024/25 | 30 | 1 | 7 | 2 |
| 2025 | 3 | 0 | 0 | 0 |
| 2025/26 | 41 | 1 | 9 | 0 |
| 2026/27 | 12 | 0 | 6 | 1 |

## Règles de contrôle

- Les buts sur rebond ne sont pas des pénalties marqués : Jibor a raté contre Berrechid le 22 novembre 2018, puis Aouk a marqué sur le ballon repoussé.
- Les séances de TAB sont exclues des colonnes de pénalties. Aucun TAB existant n’a été modifié.
- Un événement précédemment corroboré est conservé si une autre source l’omet. Exemples : les deux pénalties d’El Hajhouj contre CNaPS, le raté de Berrabah contre les FAR et celui d’Ounajem contre Lobi Stars.
- Les décalages de dates sont consignés ; les clés des fiches existantes restent inchangées.
- Les trois différences de score relevées sont signalées dans l’audit sans changer les résultats : RSB le 29 novembre 2013, Hearts of Oak le 17 octobre 2021 et SCCM le 19 octobre 2024.
- Les archives de saisons et les articles de presse complètent les comptes rendus de match ; les sources supplémentaires restent attachées aux événements.

## Fichiers de suivi

- `data/penalty_audit.json` : 586 contrôles, sources, limites et contradictions par rencontre.
- `data/penalty_evidence.json` : événements intégrés et sources, avec recoupements.
- `data/penalty_review_changes.json` : les 22 ajouts et les corrections de buts documentées.
- `data/penalty_pending.json` : événements hors rapprochement certain avec une formation.
- Les anciennes routines de recherche dans `scratch/` ne doivent pas être relancées comme un import complet : elles ne remplacent pas cet audit consolidé.
