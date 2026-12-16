# vague / b_crypto

## Prompt

```text
Différence chiffrement hachage signature ?
```

## Réponse brute du LLM (9 s, 379 mots)

# Chiffrement, hachage et signature

| | **Chiffrement** | **Hachage** | **Signature numérique** |
|---|---|---|---|
| **Objectif** | Confidentialité | Intégrité (empreinte) | Authenticité, intégrité, non-répudiation |
| **Réversible ?** | Oui (avec la clé) | Non (fonction à sens unique) | Non (on vérifie, on ne « déchiffre » pas) |
| **Clé ?** | Oui (symétrique ou asymétrique) | Non | Oui (paire de clés asymétriques) |
| **Entrée / sortie** | Message → message chiffré (taille ≈ variable) | Message → empreinte de taille fixe | Message → signature vérifiable |
| **Exemples** | AES, ChaCha20, RSA-OAEP | SHA-256, SHA-3, bcrypt (mots de passe) | RSA-PSS, ECDSA, Ed25519 |

## En bref

**Chiffrement** : on rend un message illisible pour quiconque n'a pas la clé.
- *Symétrique* : même clé pour chiffrer et déchiffrer (AES).
- *Asymétrique* : clé publique pour chiffrer, clé privée pour déchiffrer (RSA).

**Hachage** : on calcule une empreinte de taille fixe à partir de données.
- Déterministe : même entrée = même empreinte.
- Un petit changement en entrée modifie complètement la sortie.
- Impossible (en pratique) de retrouver l'entrée ou de trouver deux entrées avec la même empreinte (résistance aux collisions).
- Usages : vérifier l'intégrité d'un fichier, stocker des mots de passe (avec sel et algorithme lent : bcrypt, Argon2).

**Signature numérique** : prouve qui a émis un message et qu'il n'a pas été modifié.
1. On hache le message.
2. On signe l'empreinte avec la **clé privée** de l'émetteur.
3. Le destinataire vérifie avec la **clé publique** : si ça correspond, le message est authentique et intact.

## Idée clé

- Chiffrement → *« personne d'autre ne peut lire »*
- Hachage → *« les données n'ont pas changé »*
- Signature → *« ça vient bien de lui, et ça n'a pas changé »*

Ils se combinent souvent : par exemple, TLS utilise le chiffrement (AES), le hachage (SHA-256) et les signatures (certificats) ensemble.

## Confusions fréquentes

- Hacher ≠ chiffrer : un hash ne se « déchiffre » pas.
- Signer ≠ chiffrer : la signature n'assure pas la confidentialité, le message reste lisible.
- Un hash seul ne prouve pas l'origine : n'importe qui peut le recalculer (d'où le besoin de signature ou de HMAC).
