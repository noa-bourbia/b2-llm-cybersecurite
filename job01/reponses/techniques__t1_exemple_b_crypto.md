# techniques / t1_exemple_b_crypto

## Prompt

```text
Tu es enseignant en cryptographie appliquée. Pour des étudiants de bachelor cybersécurité, différencie chiffrement, hachage et signature numérique.
Réponds exactement sur le modèle de l'exemple suivant, une fiche par notion, rien d'autre.

Exemple (pour une autre notion) :
### Encodage
- Sert à : représenter des données dans un autre format (ex. transport en texte)
- Réversible : oui, par tout le monde, sans secret
- Clé : aucune
- Exemple : Base64 pour une pièce jointe d'e-mail
- Piège : ce n'est PAS une protection de la confidentialité
```

## Réponse brute du LLM (8 s, 330 mots)

### Chiffrement
- Sert à : garantir la confidentialité des données (seul le détenteur de la clé légitime peut les lire)
- Réversible : oui, mais uniquement avec la bonne clé (déchiffrement)
- Clé : oui, symétrique (ex. AES, même clé des deux côtés) ou asymétrique (ex. RSA, clé publique pour chiffrer, clé privée pour déchiffrer)
- Exemple : AES-256-GCM pour chiffrer une sauvegarde, ou TLS pour protéger une connexion web
- Piège : le chiffrement seul ne garantit pas l'intégrité ni l'authenticité (d'où les modes authentifiés comme GCM) ; et tout repose sur la protection de la clé

### Hachage
- Sert à : produire une empreinte de taille fixe pour vérifier l'intégrité ou stocker des mots de passe
- Réversible : non, fonction à sens unique (on ne peut pas retrouver la donnée à partir de l'empreinte)
- Clé : aucune (sauf variantes comme HMAC, qui utilisent une clé secrète)
- Exemple : SHA-256 pour vérifier l'intégrité d'un fichier téléchargé, ou Argon2/bcrypt avec sel pour stocker un mot de passe
- Piège : ce n'est PAS du chiffrement ; MD5 et SHA-1 sont cassés (collisions), et un hash simple (non salé, rapide) de mot de passe se retrouve par force brute ou tables arc-en-ciel

### Signature numérique
- Sert à : garantir l'authenticité de l'émetteur, l'intégrité du message et la non-répudiation
- Réversible : non, elle se vérifie (valide ou invalide) mais ne « se déchiffre » pas pour retrouver un secret ; le message reste lisible
- Clé : oui, asymétrique : signature avec la clé privée de l'émetteur, vérification avec sa clé publique
- Exemple : signature d'un certificat TLS par une autorité de certification, ou signature d'un binaire/commit Git (ex. RSA-PSS, ECDSA, Ed25519)
- Piège : elle ne chiffre pas le contenu (pas de confidentialité) ; en pratique on signe le hash du message, et sa valeur dépend de la protection de la clé privée et de la confiance accordée à la clé publique (certificat/PKI)
