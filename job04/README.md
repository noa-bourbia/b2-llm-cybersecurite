# Job 04 – Renseignement sur les menaces

**Objectif :** extraire des informations structurées d'un rapport public et mesurer la qualité de l'extraction.

## Rapport choisi

- **Titre :** *HOUKEN – Seeking a path by living on the edge with zero-days*
- **Référence :** CERTFR-2025-CTI-009, ANSSI / CERT-FR, version 1.1 du 1er juillet 2025, 22 pages, **TLP:CLEAR** (public)
- **URL :** https://cert.cyber.gouv.fr/cti/CERTFR-2025-CTI-009/ (PDF : https://cert.cyber.gouv.fr/uploads/CERTFR-2025-CTI-009.pdf)
- Pourquoi lui : il contient des IoC **en texte** (IP, domaines, SHA1, User-Agent). Les rapports CTI 2026 récents (Turla, CGRI) n'en ont pas, ou sont des PDF images.

Texte extrait avec `pdftotext -layout` : [`source/houken_complet.txt`](source/houken_complet.txt). Partie analysée : **section 3 « Introducing Houken »** (p. 5-11, 1 674 mots) : [`source/houken_section3.txt`](source/houken_section3.txt).

## Fichiers

| Fichier | Rôle |
|---|---|
| [`lancer_job04.py`](lancer_job04.py) | `resume`, `extraction` (section 3), `long` (rapport noyé dans 5 rapports) |
| [`reference_manuelle.json`](reference_manuelle.json) | **Liste de référence extraite à la main** (31 IoC), avec ce qui n'est volontairement pas un IoC |
| [`reponses/`](reponses/) | Résumé et JSON d'extraction bruts du LLM |
| [`evaluer.py`](evaluer.py) → [`resultats.md`](resultats.md) | Précision et rappel, calculés automatiquement |

LLM : Claude par l'abonnement (`claude -p`, alias `sonnet`, sans outil ni web), 16/12/2026, une exécution par test.

## 1. Résumé en 10 lignes

Réponse : [`reponses/resume.md`](reponses/resume.md) (8 points, ~320 mots). **Vérifié dans le texte** (recherche des passages) : UTC+8 ✅, fin d'activité fin novembre 2024 ✅, courtier d'accès initiaux ✅, lien avec UNC5174 ✅, exfiltration d'e-mails d'un ministère des Affaires étrangères d'Amérique du Sud (mars 2025) ✅, cryptominer Monero ✅, auto-correction des failles (*self-patch*) ✅, rootkit contre une entité de la défense ✅, trois cas de mouvement latéral ✅, Tor ✅. **Aucune information inventée trouvée.** Seul écart : « 10 lignes » demandées, 8 points longs rendus (≈ 25 lignes).

## 2. Format JSON défini

```json
{"iocs": {"ipv4": [{"valeur", "contexte"}], "domaines": [...], "urls": [...],
          "hashes": [{"valeur", "algo", "fichier"}], "cve": [...], "user_agents": [...]},
 "attack": [{"id", "nom", "explicite_dans_le_texte", "justification"}]}
```
Le champ `explicite_dans_le_texte` sert à séparer ce que le rapport **dit** de ce que le LLM **déduit**.

## 3. Précision et rappel (section 3)

| Catégorie | Précision | Rappel | Remarque |
|---|---|---|---|
| IPv4 | 8/8 | 8/8 | |
| Domaines | 13/13 | 13/13 | les 11 sous-domaines OAST à 32 caractères aléatoires, recopiés **sans erreur** |
| URL | 2/2 | 2/2 | `hxxp[:]//` bien réarmé en `http://` |
| SHA1 | 5/5 | 5/5 | avec le bon nom de fichier |
| CVE | 1/1 | **1/2** | **manque CVE-2021-26855** (ProxyLogon, citée dans l'encadré sur OutlookEN.aspx) |
| User-Agent | 1/1 | 1/1 | recollé correctement malgré le retour à la ligne du PDF |
| **Total** | **30/30 = 100 %** | **30/31 = 97 %** | |

- **IoC inventés ou mal recopiés : aucun.** **Pièges évités** : les sites d'hébergeurs (hosthatch.com, colocrossing.com, jvps.hosting) et les dépôts GitHub d'outils ne sont pas pris pour des IoC.
- **ATT&CK** : le rapport ne cite **aucun** identifiant Txxxx. Le LLM en propose 8, **toutes marquées « déduites »** (honnête), toutes existantes sur attack.mitre.org. Une est discutable : **T1021.004 (SSH)** pour `ssh root@134.195.90.71 -p 23`, alors que l'attaquant se connecte à **son propre** VPS, pas à une victime.

## 4. Document plus long

Le rapport Houken complet a été placé **au milieu** de 4 autres rapports du CERT-FR (`source/long/`), soit **76 643 mots** (environ 100 000 jetons), avec des pièges : numéros de section qui ressemblent à des IP (`4.1.1.1`, `3.1.1.2`), un `hash=` dans une URL de bibliographie, la version `Chrome/109.1.2.3` dans le User-Agent.

| | Précision | Rappel |
|---|---|---|
| IP, domaines, URL, SHA1, User-Agent | 29/29 | 29/29 |
| CVE (référence : les 31 CVE citées dans les 5 rapports) | 28/28 | 28/31 |
| **Total** | **57/57 = 100 %** | **57/60 = 95 %** |

- Aucun piège n'a pris : pas de `4.1.1.1` en IP, pas de `hash=` de bibliographie.
- Les 3 CVE manquées ne sont citées **que dans la bibliographie** du rapport Houken (titres d'articles) : défendable.
- Mon propre relevé automatique s'est trompé : il avait raté **CVE-2021-21974**, coupée en deux par le retour à la ligne du PDF (`CVE-2021-` / `21974`). Le LLM l'a trouvée. Corrigé dans `evaluer.py`. **Le script de vérification aussi doit être vérifié.**
- Limites apparues avec la longueur : les 14 techniques ATT&CK et les 28 CVE sont **mélangées sans dire de quel rapport elles viennent** (ex. T1451 *SIM Card Swap*, de la matrice **Mobile**, vient du rapport sur les téléphones, pas de Houken). Et le temps de réponse augmente.

**Ce qui se passe quand le texte dépasse ce que le modèle gère bien :** à 77 000 mots, **pas de dégradation mesurable** sur les IoC. Les erreurs typiques des longs documents (oubli du milieu, mélange des sources) apparaissent seulement sous forme de **mélange d'attribution**. Limite de l'essai : un seul passage, et un modèle à grande fenêtre de contexte. Avec un modèle local plus petit (Ollama), ce texte serait tronqué.

## 5. Commentaire sur les erreurs

1. **Oubli** (1) : une CVE citée dans un encadré latéral, hors du flux principal. Les éléments « en marge » (encadrés, notes) sont les plus à risque.
2. **Classement ATT&CK** (1) : une technique appliquée au mauvais acteur (connexion vers l'infrastructure de l'attaquant, pas vers la victime).
3. **Attribution** (document long) : techniques et CVE de plusieurs rapports fusionnées sans source.
4. **Aucune valeur inventée ni mal recopiée** sur 87 valeurs contrôlées, y compris des chaînes aléatoires de 32 caractères. Pour l'extraction mot à mot, le LLM est fiable **quand le texte est fourni**. Ce n'était pas le cas au job 02, quand il répondait de mémoire.
