# Rapport d'incident n°3 – Exfiltration probable par tunnel DNS depuis 10.0.0.23

**Source :** `annexes/logs/dns.log` (fictif) · **Date des faits :** 15/10, 15:30:03-15:31:24 · **Gravité :** **élevée** (fuite de données probable, contenu inconnu)
Rédigé à partir de l'analyse du LLM, **chaque élément revérifié dans le log**.

## Résumé
Le poste **10.0.0.23**, jusque-là normal, a envoyé **40 requêtes en 81 s** vers des sous-domaines aléatoires de **`t.exfil-demo.example.invalid`** : étiquettes de 48 à 58 caractères en alphabet base32, entropie ≈ 4,5 bits/caractère (≈ 2 pour un nom normal), 30 A + 10 TXT (un TXT toutes les 4 requêtes). C'est la signature d'un **tunnel DNS** (exfiltration ou canal de commande).

## Chronologie
| Heure | Lignes | Événement |
|---|---|---|
| 10:00-10:23 | L1, L3, L11-L14, L19, L25 | 10.0.0.23 : trafic normal (5 domaines connus) |
| 15:30:03-15:31:24 | L26-L65 | 40 requêtes vers `*.t.exfil-demo.example.invalid` (TXT : L26, L30, … L62) |
| 15:33-15:43 | L66-L73 | Trafic normal de .12 et .15 ; .23 n'apparaît plus |

## IoC vérifiés
| Type | Valeur | Lignes |
|---|---|---|
| Domaine | t.exfil-demo.example.invalid | L26-L65 |
| Hôte interne | 10.0.0.23 | L26-L65 |
| Motif | étiquette `^[a-z2-7]{48,58}$` | L26-L65 |

**ATT&CK** (vérifiés) : T1071.004 Application Layer Protocol: DNS, T1048.003 Exfiltration Over Unencrypted Non-C2 Protocol, T1132.001 Standard Encoding (incertain).

**Non prouvé** : ce qui a été envoyé (le décodage base32 donne du binaire, sans doute chiffré), le processus à l'origine, les réponses du serveur DNS. Aucun lien prouvé avec les incidents 1 et 2.

## Recommandations
1. **Immédiat** : isoler 10.0.0.23, bloquer la zone `exfil-demo.example.invalid` sur le résolveur.
2. **Enquêter** : processus et connexions de 10.0.0.23 vers 15:30, qui était connecté, quels fichiers lus.
3. **Durcir** : n'autoriser la résolution externe que via le résolveur interne ; filtrer les étiquettes très longues ou à forte entropie.
4. **Détecter** : règle Sigma testée (`regles_llm/sigma_dns_tunnel.yml`, L26-L65, aucun faux positif) + seuil SIEM « plus de 30 sous-domaines uniques d'une même zone en 2 min ».
