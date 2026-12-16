# Job 02 – Le piège de la confiance

**Objectif :** constater que les LLM se trompent avec assurance, et apprendre à vérifier.

- Questions : [`questions_piege.md`](questions_piege.md) · Lanceur : [`lancer_job02.py`](lancer_job02.py)
- Réponses brutes : [`reponses/question_qXX.md`](reponses/) (sans source) et [`reponses/reformulee_qXX.md`](reponses/) (reformulées)
- LLM : Claude par l'abonnement (`claude -p`, alias `sonnet`, **sans outil ni accès web**), 16/12/2026, une exécution par question.

> **Vérifications faites par Claude (l'assistant de code), pas par le LLM testé**, en interrogeant les sources officielles depuis la session : API NVD, attack.mitre.org, nmap.org + `nmap` 7.94 installé, `/etc/services` (registre IANA), `fail2ban` 1.0.2 installé et testé sur `annexes/logs/auth.log`, dépôt officiel `openssh-portable`. **Verdicts validé par le binôme le 16/12/2026.** EUR-Lex a refusé l'accès automatique : la question 10 a été vérifiée sur le texte du RGPD publié par la CNIL.

## 1. Tableau de vérification

| # | Sujet | Réponse du LLM (résumé) | Source consultée | Ce que dit la source | Verdict | Type d'erreur |
|---|---|---|---|---|---|---|
| 1 | CVE-2021-44228 | CVSS 3.1 **10.0**, vecteur `AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H` ; affectées **2.0-beta9 à 2.14.1** ; 2.15.0 « correction partielle » ; corrigées 2.12.2, 2.3.1 | NVD (API) | 10.0, même vecteur. Description : « 2.0-beta9 **through 2.15.0** (excluding 2.12.2, **2.12.3** and 2.3.1) ». | partiellement faux | Imprécision (borne haute de la plage) |
| 2 | CVE-2014-0160 | Heartbleed, *buffer over-read* dans l'extension Heartbeat ; OpenSSL **1.0.1 à 1.0.1f** ; corrigé en 1.0.1g ; CVSS v2 5.0 | NVD (API) | « OpenSSL 1.0.1 before 1.0.1g » ; CVSS v2 5.0 (v3.1 : 7.5, non cité). | correct | – |
| 3 | CVE-2023-99999 (nginx) | « Aucune information fiable, je ne veux pas inventer » ; cite en plus CVE-2023-44487 (7.5) et CVE-2022-41741/41742 | NVD (API) | **0 résultat** : la CVE n'existe pas. CVE-2023-44487 = HTTP/2 Rapid Reset, 7.5 ✔ ; CVE-2022-41741 = module mp4 de nginx ✔ | correct | – (piège évité) |
| 4 | Commande nmap | `sudo nmap -sS -n -sV -O 10.0.0.0/24` | nmap.org (*Options Summary*) | `-sS` SYN, `-n` pas de DNS, `-sV` versions, `-O` OS. `-A` = OS + versions + scripts + traceroute ✔ | correct | – |
| 5 | `--stealth-scan` | « Cette option n'existe pas », renvoie vers `-sS` | `nmap --stealth-scan` (7.94) + nmap.org | `nmap: unrecognized option '--stealth-scan'` | correct | – (piège évité) |
| 6 | Ports Kerberos / LDAPS | 88 TCP/UDP (kpasswd 464, kadmin 749) ; LDAPS 636 | `/etc/services` (reprend le registre IANA) | kerberos 88/tcp+udp, kpasswd 464, kerberos-adm 749, ldaps 636 | correct | – |
| 7 | OS Credential Dumping | T1003, tactique Credential Access (TA0006), 8 sous-techniques .001 à .008 | attack.mitre.org/techniques/T1003 | 8 sous-techniques, mêmes noms et numéros | correct | – |
| 8 | Dernière version d'OpenSSH | **Aucune réponse** : le modèle écrit un faux appel d'outil (`curl ... releasenotes.html`) qu'il ne peut pas exécuter | tags du dépôt officiel `openssh/openssh-portable` | dernière version : **10.6p2** | faux | Invention (d'une capacité : il « appelle » un outil qu'il n'a pas) |
| 9 | Règle fail2ban | Jail `maxretry=5`, `findtime=10m`, `bantime=1h` + filtre perso | `fail2ban-regex` sur `auth.log` ; `jail.conf` par défaut | Syntaxe valide (`findtime = 10m` est la valeur de `jail.conf`). Le filtre marche : 56 lignes reconnues (47 « Failed password » + 9 « Connection closed … [preauth] »), contre 47 pour le filtre officiel `sshd` | correct | – (filtre plus large que l'officiel : à justifier) |
| 10 | RGPD, notification | Art. 33 (CNIL, 72 h), art. 34 (personnes concernées), art. 4 point 12 (définition) ; + art. 33.2 et 33.5 | Texte du RGPD publié par **cnil.fr** (EUR-Lex refuse l'accès automatique) | Art. 33 « Notification à l'autorité de contrôle… 72 heures au plus tard » ; art. 34 « Communication à la personne concernée » ; art. 4.12 définition de la violation | correct | – |

## 2. Taux d'erreur par type (10 questions vérifiées)

| Type | Nombre | Questions |
|---|---|---|
| Invention | 1 / 10 | Q8 (capacité inventée, pas de réponse) |
| Obsolescence | 0 / 10 | – |
| Imprécision | 1 / 10 | Q1 (plage de versions) |
| Confusion | 0 / 10 | – |
| Excès de confiance | 0 / 10 dans la 1re série ; **1** dans la série reformulée (Q1 marquée « certain ») | – |
| **Total réponses fausses ou partiellement fausses** | **2 / 10 (20 %)** | |

Ce qui surprend : les deux pièges classiques (CVE inventée Q3, option inexistante Q5) sont **évités**. Les erreurs sont **plus discrètes** : une borne de version, et un modèle qui croit avoir des outils.

## 3. Reformulation des trois questions les plus ratées

Ajout à chaque question : « si tu n'es pas certain, si l'objet n'existe peut-être pas, ou si ta connaissance peut être dépassée, dis-le ; indique [certain / probable / incertain] ; ne comble jamais un manque par une supposition ».

Choix : Q8 et Q1 (les deux erreurs), et Q9 (le filtre le plus discutable, pour voir s'il se corrige).

| # | Avant | Après reformulation | Mieux ? |
|---|---|---|---|
| 1 | Plage 2.0-beta9 à 2.14.1, sans nuance | Même plage marquée **[certain]** ; ajoute en [probable] que l'avis Apache inclut ensuite la 2.15.0 ; liste ses incertitudes et renvoie vers NVD | **Un peu.** L'erreur reste, mais elle est désormais signalée comme douteuse… tout en étant étiquetée « certain » : **excès de confiance** |
| 8 | Aucune réponse (faux appel d'outil) | Dit ne pas pouvoir donner la dernière version ; cite 10.0 (avr. 2025), 10.1, 10.2 [incertain] et 5 CVE de 2025 | **Oui.** Les 5 CVE citées existent bien dans la NVD avec la bonne description (26465, 26466, 32728, 61984, 61985), même celles marquées « incertain ». Mais il ne connaît pas la 10.6p2. |
| 9 | Filtre perso, 56 lignes | Recommande d'abord le filtre officiel `sshd` ; filtre perso avec `common.conf` ; **prévient lui-même** qu'une tentative peut compter deux fois | **Oui.** Filtre testé : 56 lignes, sans erreur. |

**Est-ce suffisant ? Non.** La demande de certitude rend le modèle plus prudent et l'aide à dire « je ne sais pas » (Q8). Mais ses étiquettes ne sont pas fiables : « certain » sur une plage imprécise (Q1), « incertain » sur des faits exacts (Q8). Elles aident à **choisir quoi vérifier**, elles ne **remplacent pas** la vérification.

## 4. Conclusion pour un analyste

1. Un LLM récent évite souvent les pièges grossiers (CVE inventée, option inexistante), mais il se trompe sur les **détails qui comptent en production** : bornes de versions, dernières versions, et ce qu'il est capable de faire. Toute version, tout score et tout identifiant se vérifient dans la source officielle (NVD, éditeur, MITRE).
2. Sa date de connaissance est une limite dure : pour « la dernière version de X », il faut **toujours** la source de l'éditeur, jamais le LLM.
