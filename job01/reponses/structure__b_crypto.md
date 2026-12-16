# structure / b_crypto

## Prompt

```text
Rôle : tu es enseignant en cryptographie appliquée.
Public : étudiants de 2e année de bachelor cybersécurité.
Contexte : révision avant un examen ; ils confondent souvent les trois notions.
Tâche : différencie chiffrement, hachage et signature numérique.
Format de sortie : un tableau Markdown avec une ligne par notion et ces colonnes :
Objectif de sécurité | Réversible ? | Clé(s) utilisée(s) | Algorithme recommandé aujourd'hui | Algorithme à éviter | Exemple d'usage.
Puis 3 phrases maximum sur une erreur classique de chaque notion.
Contraintes : pas d'introduction ni de conclusion ; n'invente aucun nom d'algorithme ; signale si une recommandation dépend du contexte.
```

## Réponse brute du LLM (12 s, 414 mots)

| Notion | Objectif de sécurité | Réversible ? | Clé(s) utilisée(s) | Algorithme recommandé aujourd'hui | Algorithme à éviter | Exemple d'usage |
|---|---|---|---|---|---|---|
| **Chiffrement** | Confidentialité (empêcher la lecture par un tiers) | Oui, avec la bonne clé (déchiffrement) | Symétrique : une clé secrète partagée. Asymétrique : clé publique pour chiffrer, clé privée pour déchiffrer | Symétrique : AES-GCM (AES-256 ou AES-128) ou ChaCha20-Poly1305 (chiffrement authentifié). Asymétrique : RSA-OAEP, ou schéma hybride type ECIES/HPKE. *Dépend du contexte* : ChaCha20-Poly1305 est utile sans accélération matérielle AES ; en asymétrique, on chiffre surtout une clé de session, pas les données | DES, 3DES, RC4, AES-ECB (mode sans diffusion), RSA avec rembourrage PKCS#1 v1.5 | Chiffrement d'un disque, d'un fichier, d'une session TLS |
| **Hachage** | Intégrité (détecter une modification) ; empreinte | Non (fonction à sens unique) | Aucune pour un hash simple (HMAC : une clé secrète partagée) | Intégrité : SHA-256, SHA-512, SHA-3. Mots de passe : Argon2id, scrypt ou bcrypt (fonctions lentes avec sel). *Dépend du contexte* : pour stocker des mots de passe, on n'utilise pas un SHA brut ; pour authentifier un message, on utilise HMAC | MD5, SHA-1 (collisions), SHA-256 seul et non salé pour les mots de passe | Vérifier l'intégrité d'un fichier téléchargé, stocker un mot de passe |
| **Signature numérique** | Authenticité, intégrité et non-répudiation | Non (on vérifie, on ne « déchiffre » pas la signature) | Asymétrique : clé privée pour signer, clé publique pour vérifier | Ed25519 (EdDSA), ECDSA (courbes NIST type P-256), RSA-PSS. *Dépend du contexte* : le choix dépend de la compatibilité (certificats, matériel, normes imposées) | RSA avec clé trop courte (< 2048 bits), DSA, signatures sur MD5 ou SHA-1, RSA PKCS#1 v1.5 dans les nouveaux systèmes | Signer un code logiciel, un certificat TLS, un document juridique |

**Erreurs classiques**
- **Chiffrement** : croire que chiffrer suffit à garantir l'intégrité ; sans mode authentifié (GCM, Poly1305), un attaquant peut modifier le chiffré sans être détecté.
- **Hachage** : dire qu'un hash « chiffre » ou qu'on peut le « déchiffrer » ; c'est une fonction à sens unique, et un hash non salé de mot de passe se casse par dictionnaire ou tables arc-en-ciel.
- **Signature** : penser qu'elle consiste à « chiffrer avec la clé privée » et qu'elle protège le contenu ; elle ne garantit pas la confidentialité, et elle porte sur le hash du message, pas sur le message en clair.
