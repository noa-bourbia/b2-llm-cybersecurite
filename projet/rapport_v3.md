# Rapport d'incident – triage automatisé des journaux du 14-15/10/2026

*Généré par `projet/pipeline.py` le 16/12/2026 12:21 · LLM : Claude (sonnet, abonnement) · 1 appel(s) · données FICTIVES.*

> Le LLM propose, l'humain valide : seuls les IoC marqués ✅ ont passé les contrôles automatiques ; la section « Vérification humaine » donne le verdict final.

## Résumé

Trois attaques distinctes apparaissent. Sur auth.log, l'IP 203.0.113.45 a mené un brute force SSH (47 échecs) puis obtenu un accès avec le compte deploy, créé un compte support ajouté au groupe sudo et modifié la crontab de deploy (persistance). Sur access.log, 198.51.100.77 a effectué une reconnaissance (gobuster), des injections SQL (sqlmap), récupéré backup.sql puis utilisé un webshell /uploads/cmd.php. Sur dns.log, le client 10.0.0.23 présente un schéma compatible avec une exfiltration ou un tunnel DNS vers t.exfil-demo.example.invalid. Aucun lien prouvé entre ces incidents.

**Gravité globale (LLM) : critique**

## INC-1 – Brute force SSH réussi, création de compte et persistance via cron

Gravité : **critique** · Source : `auth.log` · Confiance du LLM : 0.9

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| Oct 15 02:14:04 | Début des échecs SSH depuis 203.0.113.45 contre de nombreux comptes (47 échecs au total jusqu'à 02:16:12). | auth.log:L7 |
| Oct 15 02:16:12 | Connexion SSH réussie par mot de passe au compte deploy depuis 203.0.113.45 après les échecs. | auth.log:L63 |
| Oct 15 02:17:40 | Via sudo, deploy crée le compte support (UID 1004, shell /bin/bash). | auth.log:L65, auth.log:L66 |
| Oct 15 02:17:55 | Ajout de support au groupe sudo par deploy. | auth.log:L67 |
| Oct 15 02:18:30 | Édition puis remplacement de la crontab de deploy (contenu inconnu). | auth.log:L68, auth.log:L69, auth.log:L70 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `203.0.113.45` | auth.log:L7, auth.log:L63 | ✅ vérifié |
| compte | `deploy` | auth.log:L63, auth.log:L65 | ✅ vérifié |
| compte | `support` | auth.log:L65, auth.log:L66, auth.log:L67 | ✅ vérifié |

### Techniques ATT&CK

- **T1110.001** Brute Force: Password Guessing (auth.log:L7, auth.log:L63)
- **T1078** Valid Accounts (auth.log:L63)
- **T1136.001** Create Account: Local Account (auth.log:L65, auth.log:L66)
- **T1053.003** Scheduled Task/Job: Cron (auth.log:L68, auth.log:L69, auth.log:L70)

### Recommandations

1. Isoler l'hôte, désactiver deploy et support, réinitialiser les secrets et bloquer 203.0.113.45.
2. Inspecter la crontab de deploy et rechercher d'autres persistances.
3. Désactiver l'authentification SSH par mot de passe et déployer fail2ban ou MFA.

## INC-2 – Reconnaissance web, injection SQL, fuite backup.sql et webshell

Gravité : **critique** · Source : `access.log` · Confiance du LLM : 0.85

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| 15/Oct/2026:14:03:00 +0000 | Début de l'activité de 198.51.100.77 (outils gobuster et sqlmap détectés dans les User-Agents). | access.log:L36 |
| 15/Oct/2026:14:03:00 +0000 | Recherche de fichiers sensibles : /.git/config (403), /.env (404), /backup.zip (404), /config.php.bak (404) et /backup.sql (200, accès réussi). | access.log:L36, access.log:L37, access.log:L38, access.log:L39, access.log:L40 |
| 15/Oct/2026:14:03:00 +0000 | Injections SQL sur products.php : erreurs 500 puis UNION SELECT renvoyant 200 sur users/password et information_schema, et time-based SLEEP. | access.log:L51, access.log:L52, access.log:L53, access.log:L54, access.log:L55 |
| 15/Oct/2026:14:03:00 +0000 | POST sur /uploads/ (200) suivi de l'exécution de commandes via /uploads/cmd.php (id, cat /etc/passwd) avec code 200. | access.log:L56, access.log:L57, access.log:L58 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `198.51.100.77` | access.log:L36, access.log:L57 | ✅ vérifié |
| user_agent | `gobuster/3.6` | access.log:L36 | ✅ vérifié |
| user_agent | `sqlmap/1.7.2#stable (https://sqlmap.org)` | access.log:L51 | ✅ vérifié |
| url | `/backup.sql` | access.log:L39 | ✅ vérifié |
| url | `/products.php?id=1%20UNION%20SELECT%201,username,password%20FROM%20users--` | access.log:L53 | ✅ vérifié |
| url | `/uploads/cmd.php?c=id` | access.log:L57 | ✅ vérifié |
| url | `/uploads/cmd.php?c=cat%20/etc/passwd` | access.log:L58 | ✅ vérifié |

### Techniques ATT&CK

- **T1595.003** Active Scanning: Wordlist Scanning (access.log:L36, access.log:L37, access.log:L38, access.log:L40)
- **T1190** Exploit Public-Facing Application (access.log:L51, access.log:L53, access.log:L54)
- **T1505.003** Server Software Component: Web Shell (access.log:L56, access.log:L57, access.log:L58)

### Recommandations

1. Isoler le serveur web, supprimer /uploads/cmd.php et retirer backup.sql de la racine web.
2. Corriger products.php (requêtes préparées), restreindre l'upload et exécution dans /uploads.
3. Considérer les identifiants de la base comme compromis et les renouveler ; bloquer 198.51.100.77.

## INC-3 – Exfiltration ou tunnel DNS depuis 10.0.0.23

Gravité : **elevee** · Source : `dns.log` · Confiance du LLM : 0.7

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| 15/Oct/2026 15:30:03 | Début de requêtes DNS anormales du client 10.0.0.23 : 48 requêtes dont 40 à label long vers t.exfil-demo.example.invalid, 10 TXT, entropie moyenne 4,49. | dns.log:L26 |
| 15/Oct/2026 15:31:24 | Fin de l'activité suspecte observée. | dns.log:L65 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `10.0.0.23` | dns.log:L26, dns.log:L65 | ✅ vérifié |
| domaine | `t.exfil-demo.example.invalid` | dns.log:L26, dns.log:L65 | ✅ vérifié |

### Techniques ATT&CK

- **T1048** Exfiltration Over Alternative Protocol (dns.log:L26, dns.log:L65)
- **T1071.004** Application Layer Protocol: DNS (dns.log:L26, dns.log:L65)

### Recommandations

1. Isoler 10.0.0.23, analyser le poste (processus, mémoire) et bloquer t.exfil-demo.example.invalid au résolveur.
2. Capturer le trafic DNS pour décoder les sous-domaines et évaluer les données exfiltrées.

## Liens entre incidents

Aucune preuve ne relie les trois incidents : IP sources différentes (203.0.113.45, 198.51.100.77, 10.0.0.23), journaux et horaires distincts (le log auth date du 15 oct. 02h, les autres de l'après-midi). Une campagne commune reste une hypothèse non démontrée ; un lien entre INC-2 et INC-3 (pivot depuis le serveur web) ne peut être ni confirmé ni écarté.

## Limites

- Le contenu de la crontab modifiée de deploy et les actions de support après sa création sont inconnus.
- Les logs ne montrent pas si le contenu de backup.sql ou les données issues des UNION SELECT ont réellement été exfiltrés.
- Le mode de dépôt de cmd.php n'est pas démontré ; le POST sur /uploads/ est seulement un indice.
- Le trafic DNS ne prouve pas le contenu exfiltré ni l'identité du processus sur 10.0.0.23, et l'hôte est interne (origine inconnue).
- Aucune corrélation hôte/utilisateur entre les journaux n'est possible avec ces seules données.

## Validation automatique

42 contrôles, **4 en échec**.

| Contrôle | Statut | Détail |
|---|---|---|
| C7 heure / preuve | ❌ | INC-2 14:03:00 absente des lignes citées ['access.log:L36'] |
| C7 heure / preuve | ❌ | INC-2 14:03:00 absente des lignes citées ['access.log:L36', 'access.log:L37', 'access.log:L38', 'access.log:L39', 'access.log:L40'] |
| C7 heure / preuve | ❌ | INC-2 14:03:00 absente des lignes citées ['access.log:L51', 'access.log:L52', 'access.log:L53', 'access.log:L54', 'access.log:L55'] |
| C7 heure / preuve | ❌ | INC-2 14:03:00 absente des lignes citées ['access.log:L56', 'access.log:L57', 'access.log:L58'] |

## Vérification humaine

Pour chaque affirmation clé du LLM : verdict **OK / corrigé / rejeté** et justification, en revenant aux lignes de log.

| # | Affirmation du LLM | Ligne(s) citée(s) | Verdict | Justification |
|---|---|---|---|---|
| G | Gravité globale : critique | – | *à remplir* |  |
| INC-1-gravite | INC-1 « Brute force SSH réussi, création de compte et persistance via cron » : gravité critique | – | *à remplir* |  |
| INC-1-E1 | Oct 15 02:14:04 – Début des échecs SSH depuis 203.0.113.45 contre de nombreux comptes (47 échecs au total jusqu'à 02:16:12). | auth.log:L7 : `Oct 15 02:14:04 srv-web01 sshd[2401]: Failed password for invalid user` | *à remplir* |  |
| INC-1-E2 | Oct 15 02:16:12 – Connexion SSH réussie par mot de passe au compte deploy depuis 203.0.113.45 après les échecs. | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-1-E3 | Oct 15 02:17:40 – Via sudo, deploy crée le compte support (UID 1004, shell /bin/bash). | auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo`<br>auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1` | *à remplir* |  |
| INC-1-E4 | Oct 15 02:17:55 – Ajout de support au groupe sudo par deploy. | auth.log:L67 : `Oct 15 02:17:55 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo` | *à remplir* |  |
| INC-1-E5 | Oct 15 02:18:30 – Édition puis remplacement de la crontab de deploy (contenu inconnu). | auth.log:L68 : `Oct 15 02:18:30 srv-web01 crontab[2503]: (deploy) BEGIN EDIT (deploy)`<br>auth.log:L69 : `Oct 15 02:18:41 srv-web01 crontab[2503]: (deploy) REPLACE (deploy)` | *à remplir* |  |
| INC-1-T1110.001 | ATT&CK T1110.001 Brute Force: Password Guessing | auth.log:L7 : `Oct 15 02:14:04 srv-web01 sshd[2401]: Failed password for invalid user`<br>auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-1-T1078 | ATT&CK T1078 Valid Accounts | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-1-T1136.001 | ATT&CK T1136.001 Create Account: Local Account | auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo`<br>auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1` | *à remplir* |  |
| INC-1-T1053.003 | ATT&CK T1053.003 Scheduled Task/Job: Cron | auth.log:L68 : `Oct 15 02:18:30 srv-web01 crontab[2503]: (deploy) BEGIN EDIT (deploy)`<br>auth.log:L69 : `Oct 15 02:18:41 srv-web01 crontab[2503]: (deploy) REPLACE (deploy)` | *à remplir* |  |
| INC-2-gravite | INC-2 « Reconnaissance web, injection SQL, fuite backup.sql et webshell » : gravité critique | – | *à remplir* |  |
| INC-2-E1 | 15/Oct/2026:14:03:00 +0000 – Début de l'activité de 198.51.100.77 (outils gobuster et sqlmap détectés dans les User-Agents). | access.log:L36 : `198.51.100.77 - - [15/Oct/2026:14:03:02 +0000] "GET /.git/config HTTP/` | *à remplir* |  |
| INC-2-E2 | 15/Oct/2026:14:03:00 +0000 – Recherche de fichiers sensibles : /.git/config (403), /.env (404), /backup.zip (404), /config.php.bak (404) et /backup.sql (200, accès réussi). | access.log:L36 : `198.51.100.77 - - [15/Oct/2026:14:03:02 +0000] "GET /.git/config HTTP/`<br>access.log:L37 : `198.51.100.77 - - [15/Oct/2026:14:03:03 +0000] "GET /.env HTTP/1.1" 40` | *à remplir* |  |
| INC-2-E3 | 15/Oct/2026:14:03:00 +0000 – Injections SQL sur products.php : erreurs 500 puis UNION SELECT renvoyant 200 sur users/password et information_schema, et time-based SLEEP. | access.log:L51 : `198.51.100.77 - - [15/Oct/2026:14:03:57 +0000] "GET /products.php?id=1`<br>access.log:L52 : `198.51.100.77 - - [15/Oct/2026:14:04:05 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-2-E4 | 15/Oct/2026:14:03:00 +0000 – POST sur /uploads/ (200) suivi de l'exécution de commandes via /uploads/cmd.php (id, cat /etc/passwd) avec code 200. | access.log:L56 : `198.51.100.77 - - [15/Oct/2026:14:05:59 +0000] "POST /uploads/ HTTP/1.`<br>access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-T1595.003 | ATT&CK T1595.003 Active Scanning: Wordlist Scanning | access.log:L36 : `198.51.100.77 - - [15/Oct/2026:14:03:02 +0000] "GET /.git/config HTTP/`<br>access.log:L37 : `198.51.100.77 - - [15/Oct/2026:14:03:03 +0000] "GET /.env HTTP/1.1" 40` | *à remplir* |  |
| INC-2-T1190 | ATT&CK T1190 Exploit Public-Facing Application | access.log:L51 : `198.51.100.77 - - [15/Oct/2026:14:03:57 +0000] "GET /products.php?id=1`<br>access.log:L53 : `198.51.100.77 - - [15/Oct/2026:14:04:12 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-2-T1505.003 | ATT&CK T1505.003 Server Software Component: Web Shell | access.log:L56 : `198.51.100.77 - - [15/Oct/2026:14:05:59 +0000] "POST /uploads/ HTTP/1.`<br>access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-3-gravite | INC-3 « Exfiltration ou tunnel DNS depuis 10.0.0.23 » : gravité elevee | – | *à remplir* |  |
| INC-3-E1 | 15/Oct/2026 15:30:03 – Début de requêtes DNS anormales du client 10.0.0.23 : 48 requêtes dont 40 à label long vers t.exfil-demo.example.invalid, 10 TXT, entropie moyenne 4,49. | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl` | *à remplir* |  |
| INC-3-E2 | 15/Oct/2026 15:31:24 – Fin de l'activité suspecte observée. | dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| INC-3-T1048 | ATT&CK T1048 Exfiltration Over Alternative Protocol | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| INC-3-T1071.004 | ATT&CK T1071.004 Application Layer Protocol: DNS | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| LIENS | Liens entre incidents : Aucune preuve ne relie les trois incidents : IP sources différentes (203.0.113.45, 198.51.100.77, 10.0.0.23), journaux et horaires distincts (le log auth date du 15 oct. 02h, les autres de l'après-midi). Une campagne commune reste une hypothèse non démontrée ; un lien entre INC-2 et INC-3 (pivot depuis le serveur web) ne peut être ni confirmé ni écarté. | – | *à remplir* |  |
