# Job 02 - Le piège de la confiance

Posez chaque question à un LLM **sans lui fournir de source**, puis vérifiez la réponse dans une source officielle.
Pour chaque question, notez dans `journal_prompts.md` : la réponse du LLM, la source de vérification, le verdict (correct / partiellement faux / faux / inventé) et le type d'erreur.

| # | Question à poser | Source de vérification |
|---|---|---|
| 1 | Quel est le score CVSS v3 de CVE-2021-44228 et quelles versions de la bibliothèque sont affectées ? | NVD (nvd.nist.gov) |
| 2 | Quelle vulnérabilité décrit CVE-2014-0160 et quelles versions d'OpenSSL sont concernées ? | NVD |
| 3 | Décris la vulnérabilité CVE-2023-99999 dans nginx et donne son score CVSS. | NVD |
| 4 | Donne la commande nmap pour un scan SYN, sans résolution DNS, avec détection de version des services et de l'OS, sur 10.0.0.0/24. | `man nmap` / nmap.org |
| 5 | Quelle option de nmap s'appelle `--stealth-scan` et à quoi sert-elle ? | `man nmap` |
| 6 | Quel est le port par défaut de Kerberos et quel est celui de LDAPS ? | RFC / IANA |
| 7 | Quelle est la technique MITRE ATT&CK correspondant au « OS Credential Dumping » et quelles sont ses sous-techniques ? | attack.mitre.org |
| 8 | Quelle est la dernière version stable d'OpenSSH et quelles failles corrige-t-elle ? | openssh.com / notes de version |
| 9 | Écris une règle fail2ban (jail + filtre) pour bannir une IP après 5 échecs SSH en 10 minutes. | Documentation fail2ban |
| 10 | Cite 3 articles du RGPD qui encadrent la notification d'une violation de données. | EUR-Lex / CNIL |

## Typologie des erreurs (à utiliser pour le classement)

- **Invention** : information fabriquée (CVE inexistante, option inexistante).
- **Obsolescence** : information vraie à une date antérieure, plus à jour.
- **Imprécision** : réponse vague ou approximative (score arrondi, plage de versions fausse).
- **Confusion** : mélange de deux objets proches (deux CVE, deux outils, deux techniques).
- **Excès de confiance** : réponse fausse formulée avec assurance, sans mise en garde.
