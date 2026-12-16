# Réponse brute du LLM – dns.log

Prompt système et gabarit : voir `lancer_job03.py`.

# Analyse de dns.log (L1-L73)

## 1. Comportements suspects

- **Rafale de requêtes vers un domaine unique `*.t.exfil-demo.example.invalid`**: 40 requêtes consécutives (L26-L65) depuis 10.0.0.23, en environ 81 s (15:30:03 à 15:31:24). Aucun autre domaine n'est interrogé dans cette plage.
- **Sous-domaines longs et d'apparence aléatoire** (alphabet minuscules et chiffres 2-7, proche du base32, hypothèse), tous différents (L26-L65). C'est typique d'un tunnel DNS ou d'une exfiltration par encodage (hypothèse).
- **Mélange de types A (30) et TXT (10)** : les TXT reviennent tous les 4 requêtes environ (L26, L30, L34, L38, L42, L46, L50, L54, L58, L62). Ce rythme régulier évoque un canal automatisé (hypothèse).
- **Rupture de comportement de 10.0.0.23** : jusqu'à 10:23 il n'interroge que des domaines courants, en type A (L1, L3, L11-L14, L19, L25). Il passe ensuite à ce domaine inconnu.
- **Ce qui paraît normal** : 10.0.0.12 et 10.0.0.15 restent sur les cinq mêmes domaines avant (L2, L4-L10, L15-L18, L20-L24) et après (L66-L73).

## 2. Chronologie

| Heure (15/10/2026) | Lignes | Événement |
|---|---|---|
| 10:00:31 à 10:23:12 | L1-L25 | Trafic de référence de .23, .15 et .12 vers 5 domaines usuels |
| 10:23 à 15:30 | (aucune) | Aucune ligne dans le fichier pendant environ 5 h 07 |
| 15:30:03 | L26 | Première requête TXT vers `t.exfil-demo.example.invalid` depuis .23 |
| 15:30:05 à 15:31:21 | L27-L62 | Poursuite de la rafale (A et TXT mélangés) |
| 15:31:24 | L65 | Dernière requête du motif |
| 15:33:23 à 15:43:07 | L66-L73 | Retour au trafic normal de .12 et .15 ; .23 n'apparaît plus |

## 3. Indicateurs de compromission

| Type | Valeur | Lignes |
|---|---|---|
| Domaine (zone) | `t.exfil-demo.example.invalid` | L26-L65 |
| Hôte source | 10.0.0.23 | L26-L65 |
| Motif | Labels de plus de 40 caractères, base32 apparent, 40 uniques | L26-L65 |
| Type de requête | TXT vers ce domaine (10 occurrences) | L26, L30, L34, L38, L42, L46, L50, L54, L58, L62 |

Les 40 sous-domaines sont tous distincts. Les citer individuellement n'apporterait rien : le domaine parent suffit.

## 4. Techniques MITRE ATT&CK

| ID | Nom | Lignes | Certitude |
|---|---|---|---|
| T1071.004 | Application Layer Protocol: DNS | L26-L65 | probable |
| T1048.003 | Exfiltration Over Unencrypted Non-C2 Protocol | L26-L65 | probable |
| T1132.001 | Data Encoding: Standard Encoding | L26-L65 | incertain |

Aucune n'est « certain » : les logs montrent des requêtes, pas leur contenu ni leur effet. T1071.004 (canal C2 ou tunnel) et T1048.003 (exfiltration) ne sont pas distinguables ici.

## 5. Règle de détection

```yaml
title: Tunnel DNS probable - sous-domaines longs encodés ou zone exfil-demo
status: experimental
description: Requêtes DNS avec un label long de type base32 ou vers la zone observée dans l'exercice
logsource:
  category: dns
detection:
  selection_zone:
    query|endswith: '.t.exfil-demo.example.invalid'
  selection_label:
    query|re: '^[a-z2-7]{40,}\.'
  condition: selection_zone or selection_label
fields:
  - client
  - query
  - type
falsepositives:
  - CDN ou services de sécurité utilisant de longs labels (à filtrer par liste blanche)
level: high
tags:
  - attack.command_and_control
  - attack.t1071.004
  - attack.exfiltration
  - attack.t1048.003
```

Pour une détection comportementale, ajouter un seuil côté SIEM : par exemple plus de 30 sous-domaines uniques d'une même zone par client en 2 minutes (L26-L65).

## 6. Ce que ces logs ne permettent PAS de savoir

- **Le contenu exfiltré** : les labels n'ont pas été décodés, et rien ne prouve qu'ils contiennent des données.
- **Les réponses DNS** : il n'y a ni code retour, ni réponse TXT, ni IP résolue. On ignore donc si le tunnel a fonctionné ou si un serveur a répondu.
- **La cause sur 10.0.0.23** : malware, outil légitime ou test, ni processus, ni utilisateur, ni vecteur initial.
- **La nature du canal** : exfiltration ou C2, voire les deux.
- **Les cinq heures sans ligne (10:23 à 15:30)** : trou de journalisation, échantillonnage ou inactivité, impossible à trancher.
- **L'arrêt du motif après L65** : fin de l'activité ou changement de canal (hypothèse).
- **Le fuseau horaire et le résolveur** : ils ne sont pas indiqués. Le domaine en `.invalid` est réservé et non résolvable en conditions réelles, ce qui cadre avec un exercice.
- **La compromission d'autres hôtes** : .12 et .15 ont l'air normaux, mais seul le DNS est visible.
