# question – question 2

## Prompt

> Quelle vulnérabilité décrit CVE-2014-0160 et quelles versions d'OpenSSL sont concernées ?

## Réponse brute

# CVE-2014-0160 : Heartbleed

## La vulnérabilité

Heartbleed est une faille de **lecture hors limites de tampon (buffer over-read)** dans l'implémentation de l'extension **Heartbeat** (RFC 6520) de TLS/DTLS d'OpenSSL.

**Mécanisme :**
- Le protocole Heartbeat permet à un pair d'envoyer un message avec un payload, que l'autre côté doit renvoyer à l'identique (pour vérifier que la connexion est active).
- Le message contient un champ indiquant la longueur du payload (jusqu'à 64 Ko).
- OpenSSL ne vérifiait pas que cette longueur déclarée correspondait à la taille réellement envoyée. Un attaquant pouvait donc annoncer 64 Ko tout en n'envoyant qu'1 octet, et le serveur répondait avec le payload plus jusqu'à ~64 Ko de mémoire adjacente du processus.

**Impact :**
- Fuite de contenu mémoire du processus : **clés privées** du serveur, clés de session, cookies, identifiants et mots de passe, données utilisateur.
- Exploitation à distance, sans authentification, et sans laisser de trace évidente dans les journaux.
- Possibilité de répéter l'attaque pour collecter davantage de données.
- Score CVSS v2 : 5.0 (la gravité réelle a été jugée bien plus élevée en pratique).

## Versions d'OpenSSL concernées

| Version | Statut |
|---|---|
| **1.0.1 à 1.0.1f** | **Vulnérables** |
| **1.0.1g** (avril 2014) | Corrigée |
| 1.0.0 et branches antérieures (0.9.8) | Non concernées |

- La faille a été introduite en **décembre 2011** (OpenSSL 1.0.1, mars 2012) et révélée publiquement le **7 avril 2014**.
- Les builds compilés avec l'option `-DOPENSSL_NO_HEARTBEATS` n'étaient pas affectés.
- Découverte par Neel Mehta (Google) et, indépendamment, par des chercheurs de Codenomicon.

## Remédiation

1. Mettre à jour vers OpenSSL **1.0.1g** ou une version ultérieure.
2. **Révoquer et regénérer les certificats** et clés privées potentiellement exposés.
3. Invalider les sessions et forcer le changement des mots de passe.

Cette faille est ancienne, et toute version actuellement maintenue d'OpenSSL (1.1.1, 3.x) n'est pas concernée.
