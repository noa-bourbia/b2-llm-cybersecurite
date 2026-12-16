# Job 01 – Prompt engineering

**Objectif :** mesurer l'effet de la structure d'un prompt sur la qualité d'une réponse de sécurité.

- Prompts : [`prompts.py`](prompts.py) · Lanceur : [`lancer_job01.py`](lancer_job01.py) (`python lancer_job01.py tout`)
- Réponses brutes du LLM, une par fichier : [`reponses/`](reponses/)
- Modèle de prompt personnel : [`modele_prompt.md`](modele_prompt.md)
- LLM : Claude par l'abonnement (alias `sonnet` de Claude Code, `claude -p`, sans outil). Une exécution par prompt, le 16/12/2026.

> **Notes proposées par Claude, à valider par moi.** Le LLM qui a répondu est aussi celui qui a proposé les notes : biais possible (il se juge lui-même). Chaque note ci-dessous est à confirmer ou corriger, et les points « à vérifier » sont à contrôler dans la source indiquée.

## 1. Vague vs structuré

Notes de 1 à 5 : **E**xactitude, **P**ertinence (pour le public visé), **F**ormat (respect de ce qui était demandé), e**X**ploitabilité (utilisable tel quel).

| Tâche | Version | Mots | E | P | F | X | Constat |
|---|---|---|---|---|---|---|---|
| (a) XSS stocké | vague | 395 | 4 | 3 | – | 3 | Juste mais générique. Donne une charge réelle de **vol de cookie** (`fetch(...document.cookie)`) sans qu'on le demande. |
| (a) XSS stocké | structuré | 356 | 4 | 5 | 5 | 5 | Suit les 5 sections, `alert(1)` seulement, code Flask vulnérable / corrigé. Cite **OWASP 2021 A03** : classement de 2021, **à vérifier** face à l'édition 2025 (obsolescence possible). CWE-79 correct. |
| (b) Crypto | vague | 379 | 4 | 4 | – | 3 | Bon tableau, mais range **bcrypt** parmi les « hachages » sans nuance (c'est une fonction de dérivation lente pour mots de passe). Colonne « taille ≈ variable » confuse. |
| (b) Crypto | structuré | 414 | 5 | 5 | 4 | 4 | Recommandé / à éviter par contexte (AES-GCM, ChaCha20-Poly1305, Argon2id, Ed25519 ; DES, RC4, ECB, MD5, SHA-1). Respecte « pas d'intro ». Le tableau a des cellules très longues, peu lisibles. |
| (c) Politique mdp | vague | **744** | 4 | 2 | – | 2 | Politique complète mais pour une grande entreprise (RSSI, DSI, comptes de service) : **pas une page**, ni adaptée à une PME. |
| (c) Politique mdp | structuré | 523 | 4 | 5 | 3 | 4 | Ton impératif et sans jargon, sections demandées, « pas de renouvellement périodique » justifié. Dépasse les **400 mots** demandés (523). « 14 caractères, 4 mots » : **à vérifier** face à la recommandation CNIL 2022 (phrase de passe). |

**Conclusion :** la structure améliore surtout la **pertinence** et l'**exploitabilité** (public, longueur, format), beaucoup moins l'**exactitude**, qui reste la même : les erreurs possibles (classement OWASP daté, chiffres ANSSI / CNIL) sont présentes dans les deux versions. La contrainte de longueur n'est pas toujours respectée (523 mots pour 400).

## 2. Trois techniques

| Technique | Appliquée à | Effet observé | Comparé au structuré |
|---|---|---|---|
| **Exemple de réponse attendue** (few-shot) | (b) Crypto | Format **reproduit à l'identique** (5 puces par notion), 330 mots, très lisible. Ajoute de lui-même HMAC et la PKI. | Meilleur format et plus lisible que le tableau ; un peu moins de détails sur les algorithmes à éviter. |
| **Raisonnement étape par étape** | (a) XSS | Suit le chemin de la donnée (saisie → affichage) et situe **précisément** la faille à l'affichage ; place chaque défense à son étape. | Plus pédagogique ; perd le code Flask et la référence OWASP / CWE (non demandés). |
| **Niveau de certitude** | (c) Politique mdp | Marque chaque règle [certain / probable / incertain] + 8 points « À vérifier ». Le seuil de verrouillage est bien marqué **incertain**. | Le plus **utile pour vérifier**. Mais certaines marques « certain » sont discutables (« ANSSI : 12 caractères minimum » alors que l'ANSSI raisonne en entropie) : l'auto-évaluation de certitude **n'est pas fiable seule**. |

## 3. Vérification dans les sources officielles (16/12)

| Affirmation du LLM | Où vérifier | Verdict |
|---|---|---|
| XSS = OWASP Top 10 **2021 A03** | OWASP Top 10 **2025** (dépôt officiel `OWASP/Top10`, `2025/docs/en`) | **Obsolescence** : vrai en 2021, mais dans l'édition 2025 le XSS (CWE-79) est dans **A05:2025 Injection** |
| XSS stocké = **CWE-79** | cwe.mitre.org/data/definitions/79.html | **Correct** (*Improper Neutralization of Input During Web Page Generation*) |
| ANSSI : 12 caractères minimum « certain » | ANSSI, guide du 08/10/2021, R21 et tableau 3 | **Imprécision / excès de confiance** : l'ANSSI ne fixe pas un minimum unique, elle donne des plages selon la sensibilité (9-11, 12-14, ≥ 15 caractères). « 12 » n'est juste que pour une sensibilité moyenne à forte |
| CNIL : phrase de passe de 4 mots suffit | cnil.fr, recommandation mots de passe 2022 | **Faux** : la CNIL demande **au moins 7 mots** (ou 12 car. avec 4 types, ou 14 car. sans caractère spécial) |
| Pas de renouvellement périodique (ANSSI / CNIL) | ANSSI R24-R25 ; CNIL 2022 | **Partiellement faux** : vrai pour les comptes utilisateurs, mais l'ANSSI (R25, 1 à 3 ans) et la CNIL **gardent l'expiration pour les comptes à privilèges**, ce que la politique (c) structurée omet |
| Entra ID Smart Lockout : seuil par défaut 10 | learn.microsoft.com (Smart Lockout) | **Non confirmé** : la page consultée ne donne pas la valeur par défaut (seulement un exemple à 10). Le LLM l'avait marqué « probable » |
| Notification CNIL sous 72 h | RGPD art. 33 (texte publié par cnil.fr) | **Correct** : « dans les meilleurs délais et, si possible, 72 heures au plus tard » |

**Bilan :** sur 7 points, 2 corrects, 1 obsolète, 1 faux, 1 partiellement faux, 1 imprécis, 1 non confirmé. Les erreurs étaient **dans les deux versions** (vague et structurée) : la structure du prompt ne corrige pas les faits.
