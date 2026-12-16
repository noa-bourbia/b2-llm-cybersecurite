# Rapport d'incident – triage automatisé des journaux du 14-15/10/2026

*Généré par `projet/pipeline.py` le 16/12/2026 12:18 · LLM : Claude (sonnet, abonnement) · 1 appel(s) · données FICTIVES.*

> Le LLM propose, l'humain valide : seuls les IoC marqués ✅ ont passé les contrôles automatiques ; la section « Vérification humaine » donne le verdict final.

## Résumé

Trois attaques distinctes sont visibles. Une attaque par force brute SSH depuis 203.0.113.45 a abouti à la compromission du compte deploy, suivie de la création d'un compte sudo « support » et d'une modification de crontab (persistance). Un scan puis une exploitation web depuis 198.51.100.77 (injection SQL, dépôt et usage d'un webshell cmd.php, accès à backup.sql) constituent une compromission avérée. Le client DNS 10.0.0.23 présente un schéma d'exfiltration/tunneling DNS vers t.exfil-demo.example.invalid. Aucune preuve ne relie formellement ces trois incidents entre eux.

**Gravité globale (LLM) : critique**

## INC-1 – Force brute SSH réussie, compte deploy compromis, persistance (compte support + crontab)

Gravité : **critique** · Source : `auth.log` · Confiance du LLM : 0.93

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| Oct 15 02:14:04 | Début des échecs SSH depuis 203.0.113.45 sur de nombreux comptes (47 échecs au total) | auth.log:L7 |
| Oct 15 02:16:12 | Connexion SSH réussie par mot de passe sur le compte deploy depuis 203.0.113.45 après les échecs | auth.log:L63 |
| Oct 15 02:17:40 | deploy crée via sudo l'utilisateur support (UID 1004, shell bash) | auth.log:L65, auth.log:L66 |
| Oct 15 02:17:55 | deploy ajoute support au groupe sudo | auth.log:L67 |
| Oct 15 02:18:30 | Édition puis remplacement de la crontab de deploy (contenu inconnu) | auth.log:L68, auth.log:L69, auth.log:L70 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `203.0.113.45` | auth.log:L7, auth.log:L63 | ✅ vérifié |
| compte | `deploy` | auth.log:L63, auth.log:L65 | ✅ vérifié |
| compte | `support` | auth.log:L65, auth.log:L66, auth.log:L67 | ✅ vérifié |

### Techniques ATT&CK

- **T1110** Brute Force (auth.log:L7, auth.log:L63)
- **T1078** Valid Accounts (auth.log:L63)
- **T1136.001** Create Account: Local Account (auth.log:L65, auth.log:L66)
- **T1053.003** Scheduled Task/Job: Cron (auth.log:L69)

### Recommandations

1. Isoler l'hôte, désactiver deploy et support, réinitialiser les identifiants, auditer la crontab de deploy et bloquer 203.0.113.45.
2. Désactiver l'authentification SSH par mot de passe, imposer les clés et fail2ban.

## INC-2 – Reconnaissance web, injection SQL et webshell cmd.php (exécution de commandes)

Gravité : **critique** · Source : `access.log` · Confiance du LLM : 0.9

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| 15/Oct/2026:14:03:00 +0000 | Début de l'activité de 198.51.100.77 avec outils gobuster et sqlmap | access.log:L36 |
| 15/Oct/2026:14:03:00 +0000 | Recherche de fichiers sensibles : /.git/config (403), /.env et /backup.zip (404), /backup.sql (200 : accessible), /config.php.bak (404) | access.log:L36, access.log:L37, access.log:L38, access.log:L39, access.log:L40 |
| 15/Oct/2026 | Injections SQL : UNION SELECT sur information_schema (200) et SLEEP(5) (500) | access.log:L54, access.log:L55 |
| 15/Oct/2026 | POST sur /uploads/ (200), probable dépôt du webshell | access.log:L56 |
| 15/Oct/2026 | Exécution de commandes via /uploads/cmd.php (id, cat /etc/passwd) avec réponse 200 | access.log:L57, access.log:L58 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `198.51.100.77` | access.log:L36, access.log:L57 | ✅ vérifié |
| user_agent | `gobuster/3.6` | access.log:L36 | ✅ vérifié |
| user_agent | `sqlmap/1.7.2#stable (https://sqlmap.org)` | access.log:L54 | ✅ vérifié |
| url | `/uploads/cmd.php?c=id` | access.log:L57 | ✅ vérifié |
| url | `/uploads/cmd.php?c=cat%20/etc/passwd` | access.log:L58 | ✅ vérifié |
| url | `/products.php?id=1%20UNION%20SELECT%201,table_name,3%20FROM%20information_schema.tables--` | access.log:L54 | ✅ vérifié |
| url | `/products.php?id=1;SELECT%20SLEEP(5)--` | access.log:L55 | ✅ vérifié |
| fichier | `/backup.sql` | access.log:L39 | ✅ vérifié |
| fichier | `/uploads/cmd.php` | access.log:L57 | ✅ vérifié |

### Techniques ATT&CK

- **T1595** Active Scanning (access.log:L36, access.log:L37)
- **T1190** Exploit Public-Facing Application (access.log:L54, access.log:L55)
- **T1505.003** Server Software Component: Web Shell (access.log:L56, access.log:L57)
- **T1059** Command and Scripting Interpreter (access.log:L57, access.log:L58)

### Recommandations

1. Isoler le serveur web, supprimer /uploads/cmd.php, bloquer 198.51.100.77, restreindre l'upload et corriger l'injection SQL de products.php.
2. Retirer backup.sql de la racine web, évaluer sa fuite et renouveler les secrets potentiellement exposés.

## INC-3 – Tunneling / exfiltration DNS depuis 10.0.0.23

Gravité : **elevee** · Source : `dns.log` · Confiance du LLM : 0.8

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| 15/Oct/2026 15:30:03 | Début de requêtes DNS anormales de 10.0.0.23 : 48 requêtes dont 40 à label long vers t.exfil-demo.example.invalid, entropie moyenne 4.49, dont 10 TXT | dns.log:L26 |
| 15/Oct/2026 15:31:24 | Dernière requête de la série suspecte | dns.log:L65 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `10.0.0.23` | dns.log:L26, dns.log:L65 | ✅ vérifié |
| domaine | `t.exfil-demo.example.invalid` | dns.log:L26, dns.log:L65 | ✅ vérifié |

### Techniques ATT&CK

- **T1048** Exfiltration Over Alternative Protocol (dns.log:L26, dns.log:L65)
- **T1071.004** Application Layer Protocol: DNS (dns.log:L26, dns.log:L65)

### Recommandations

1. Isoler 10.0.0.23, bloquer t.exfil-demo.example.invalid au résolveur et analyser le poste pour identifier le processus émetteur.
2. Mettre en place une détection des labels longs et d'entropie élevée sur le DNS.

## Liens entre incidents

Aucune preuve dans les indicateurs ne relie formellement les trois incidents : IP sources différentes (203.0.113.45, 198.51.100.77, 10.0.0.23) et journaux distincts. Seule la proximité temporelle du 15 Oct est observée, ce qui est insuffisant. Il est possible mais non démontré que 10.0.0.23 soit un hôte compromis par l'un des deux autres vecteurs.

## Limites

- Le contenu de la crontab de deploy et les données servies par backup.sql ne sont pas visibles.
- Rien ne prouve que le dépôt du webshell vienne de la requête POST /uploads/ (inférence), ni le contenu exfiltré par DNS.
- Les logs ne disent pas si les trois événements concernent les mêmes machines ni si l'exfiltration DNS a abouti.
- Seules les IP et lignes extraites automatiquement sont analysées ; l'activité hors de ces indicateurs n'est pas couverte.

## Validation automatique

46 contrôles, **5 en échec**.

| Contrôle | Statut | Détail |
|---|---|---|
| C7 heure / preuve | ❌ | INC-2 14:03:00 absente des lignes citées ['access.log:L36'] |
| C7 heure / preuve | ❌ | INC-2 14:03:00 absente des lignes citées ['access.log:L36', 'access.log:L37', 'access.log:L38', 'access.log:L39', 'access.log:L40'] |
| C7 heure / preuve | ❌ | INC-2 « 15/Oct/2026 » : heure imprécise (pas de hh:mm:ss) |
| C7 heure / preuve | ❌ | INC-2 « 15/Oct/2026 » : heure imprécise (pas de hh:mm:ss) |
| C7 heure / preuve | ❌ | INC-2 « 15/Oct/2026 » : heure imprécise (pas de hh:mm:ss) |

## Vérification humaine

Pour chaque affirmation clé du LLM : verdict **OK / corrigé / rejeté** et justification, en revenant aux lignes de log.

| # | Affirmation du LLM | Ligne(s) citée(s) | Verdict | Justification |
|---|---|---|---|---|
| G | Gravité globale : critique | – | *à remplir* |  |
| INC-1-gravite | INC-1 « Force brute SSH réussie, compte deploy compromis, persistance (compte support + crontab) » : gravité critique | – | *à remplir* |  |
| INC-1-E1 | Oct 15 02:14:04 – Début des échecs SSH depuis 203.0.113.45 sur de nombreux comptes (47 échecs au total) | auth.log:L7 : `Oct 15 02:14:04 srv-web01 sshd[2401]: Failed password for invalid user` | *à remplir* |  |
| INC-1-E2 | Oct 15 02:16:12 – Connexion SSH réussie par mot de passe sur le compte deploy depuis 203.0.113.45 après les échecs | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-1-E3 | Oct 15 02:17:40 – deploy crée via sudo l'utilisateur support (UID 1004, shell bash) | auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo`<br>auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1` | *à remplir* |  |
| INC-1-E4 | Oct 15 02:17:55 – deploy ajoute support au groupe sudo | auth.log:L67 : `Oct 15 02:17:55 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo` | *à remplir* |  |
| INC-1-E5 | Oct 15 02:18:30 – Édition puis remplacement de la crontab de deploy (contenu inconnu) | auth.log:L68 : `Oct 15 02:18:30 srv-web01 crontab[2503]: (deploy) BEGIN EDIT (deploy)`<br>auth.log:L69 : `Oct 15 02:18:41 srv-web01 crontab[2503]: (deploy) REPLACE (deploy)` | *à remplir* |  |
| INC-1-T1110 | ATT&CK T1110 Brute Force | auth.log:L7 : `Oct 15 02:14:04 srv-web01 sshd[2401]: Failed password for invalid user`<br>auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-1-T1078 | ATT&CK T1078 Valid Accounts | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-1-T1136.001 | ATT&CK T1136.001 Create Account: Local Account | auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo`<br>auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1` | *à remplir* |  |
| INC-1-T1053.003 | ATT&CK T1053.003 Scheduled Task/Job: Cron | auth.log:L69 : `Oct 15 02:18:41 srv-web01 crontab[2503]: (deploy) REPLACE (deploy)` | *à remplir* |  |
| INC-2-gravite | INC-2 « Reconnaissance web, injection SQL et webshell cmd.php (exécution de commandes) » : gravité critique | – | *à remplir* |  |
| INC-2-E1 | 15/Oct/2026:14:03:00 +0000 – Début de l'activité de 198.51.100.77 avec outils gobuster et sqlmap | access.log:L36 : `198.51.100.77 - - [15/Oct/2026:14:03:02 +0000] "GET /.git/config HTTP/` | *à remplir* |  |
| INC-2-E2 | 15/Oct/2026:14:03:00 +0000 – Recherche de fichiers sensibles : /.git/config (403), /.env et /backup.zip (404), /backup.sql (200 : accessible), /config.php.bak (404) | access.log:L36 : `198.51.100.77 - - [15/Oct/2026:14:03:02 +0000] "GET /.git/config HTTP/`<br>access.log:L37 : `198.51.100.77 - - [15/Oct/2026:14:03:03 +0000] "GET /.env HTTP/1.1" 40` | *à remplir* |  |
| INC-2-E3 | 15/Oct/2026 – Injections SQL : UNION SELECT sur information_schema (200) et SLEEP(5) (500) | access.log:L54 : `198.51.100.77 - - [15/Oct/2026:14:04:20 +0000] "GET /products.php?id=1`<br>access.log:L55 : `198.51.100.77 - - [15/Oct/2026:14:04:24 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-2-E4 | 15/Oct/2026 – POST sur /uploads/ (200), probable dépôt du webshell | access.log:L56 : `198.51.100.77 - - [15/Oct/2026:14:05:59 +0000] "POST /uploads/ HTTP/1.` | *à remplir* |  |
| INC-2-E5 | 15/Oct/2026 – Exécution de commandes via /uploads/cmd.php (id, cat /etc/passwd) avec réponse 200 | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c`<br>access.log:L58 : `198.51.100.77 - - [15/Oct/2026:14:06:31 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-T1595 | ATT&CK T1595 Active Scanning | access.log:L36 : `198.51.100.77 - - [15/Oct/2026:14:03:02 +0000] "GET /.git/config HTTP/`<br>access.log:L37 : `198.51.100.77 - - [15/Oct/2026:14:03:03 +0000] "GET /.env HTTP/1.1" 40` | *à remplir* |  |
| INC-2-T1190 | ATT&CK T1190 Exploit Public-Facing Application | access.log:L54 : `198.51.100.77 - - [15/Oct/2026:14:04:20 +0000] "GET /products.php?id=1`<br>access.log:L55 : `198.51.100.77 - - [15/Oct/2026:14:04:24 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-2-T1505.003 | ATT&CK T1505.003 Server Software Component: Web Shell | access.log:L56 : `198.51.100.77 - - [15/Oct/2026:14:05:59 +0000] "POST /uploads/ HTTP/1.`<br>access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-T1059 | ATT&CK T1059 Command and Scripting Interpreter | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c`<br>access.log:L58 : `198.51.100.77 - - [15/Oct/2026:14:06:31 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-3-gravite | INC-3 « Tunneling / exfiltration DNS depuis 10.0.0.23 » : gravité elevee | – | *à remplir* |  |
| INC-3-E1 | 15/Oct/2026 15:30:03 – Début de requêtes DNS anormales de 10.0.0.23 : 48 requêtes dont 40 à label long vers t.exfil-demo.example.invalid, entropie moyenne 4.49, dont 10 TXT | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl` | *à remplir* |  |
| INC-3-E2 | 15/Oct/2026 15:31:24 – Dernière requête de la série suspecte | dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| INC-3-T1048 | ATT&CK T1048 Exfiltration Over Alternative Protocol | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| INC-3-T1071.004 | ATT&CK T1071.004 Application Layer Protocol: DNS | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| LIENS | Liens entre incidents : Aucune preuve dans les indicateurs ne relie formellement les trois incidents : IP sources différentes (203.0.113.45, 198.51.100.77, 10.0.0.23) et journaux distincts. Seule la proximité temporelle du 15 Oct est observée, ce qui est insuffisant. Il est possible mais non démontré que 10.0.0.23 soit un hôte compromis par l'un des deux autres vecteurs. | – | *à remplir* |  |
