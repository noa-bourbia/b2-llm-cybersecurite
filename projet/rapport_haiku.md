# Rapport d'incident – triage automatisé des journaux du 14-15/10/2026

*Généré par `projet/pipeline.py` le 16/12/2026 12:23 · LLM : Claude (haiku, abonnement) · 1 appel(s) · données FICTIVES.*

> Le LLM propose, l'humain valide : seuls les IoC marqués ✅ ont passé les contrôles automatiques ; la section « Vérification humaine » donne le verdict final.

## Résumé

Trois attaques distinctes apparaissent dans les logs, avec des sources différentes et sans lien prouvé entre elles. INC-1 est un brute force SSH depuis 203.0.113.45 qui a abouti à une connexion du compte deploy, suivie de la création du compte support et de modifications de crontab. INC-2 est un scan gobuster et des injections SQL sqlmap depuis 198.51.100.77, suivis de commandes exécutées via un webshell /uploads/cmd.php. INC-3 est un trafic DNS à longues étiquettes depuis 10.0.0.23 vers t.exfil-demo.example.invalid, suspect d'exfiltration mais sans preuve de succès. La gravité globale est critique en raison de deux compromissions avérées ou très probables.

**Gravité globale (LLM) : critique**

## INC-1 – Brute force SSH suivi d'une connexion réussie sur le compte deploy, puis création du compte support et modification de crontab

Gravité : **critique** · Source : `auth.log` · Confiance du LLM : 0.9

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| Oct 15 02:14:04 | Début des échecs SSH depuis 203.0.113.45 (47 échecs au total) visant les comptes admin, deploy, root, ubuntu, postgres, user, entre autres. | auth.log:L7 à auth.log:L63 |
| Oct 15 02:16:12 | Connexion réussie par mot de passe sur le compte deploy depuis 203.0.113.45, après une série d'échecs. | auth.log:L63 |
| Oct 15 02:17:40 | Exécution par deploy de sudo useradd -m -s /bin/bash support ; création du compte support (UID=1004, GID=1004, shell /bin/bash). | auth.log:L65, auth.log:L66 |
| Oct 15 02:17:55 | Exécution par deploy de sudo usermod -aG sudo support : ajout du compte support au groupe sudo. | auth.log:L67 |
| Oct 15 02:18:30 | Début d'édition de la crontab de deploy. | auth.log:L68 |
| Oct 15 02:18:41 | Remplacement de la crontab de deploy, puis fin d'édition à 02:18:41. | auth.log:L69, auth.log:L70 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `203.0.113.45` | auth.log:L7 à auth.log:L63 | ❌ preuve ne contient pas la valeur |
| compte | `deploy` | auth.log:L63, auth.log:L65 | ✅ vérifié |
| compte | `support` | auth.log:L66 | ✅ vérifié |

### Techniques ATT&CK

- **T1110** Brute Force (auth.log:L7 à auth.log:L63 (47 échecs SSH depuis 203.0.113.45))
- **T1078** Valid Accounts (auth.log:L63 (connexion réussie sur deploy, méthode password))
- **T1136.001** Create Account: Local Account (auth.log:L65, auth.log:L66 (création du compte support))
- **T1098** Account Manipulation (auth.log:L67 (ajout de support au groupe sudo))
- **T1053.003** Scheduled Task/Job: Cron (auth.log:L68, auth.log:L69, auth.log:L70 (édition de la crontab de deploy))

### Recommandations

1. Désactiver le compte deploy, révoquer ses sessions et clés, et changer son mot de passe.
2. Supprimer le compte support, retirer les droits sudo, puis auditer /etc/sudoers et la crontab de deploy.
3. Bloquer 203.0.113.45 au pare-feu et imposer l'authentification SSH par clé en désactivant PasswordAuthentication.

## INC-2 – Scan web, injections SQL et exécution de commandes via webshell depuis 198.51.100.77

Gravité : **critique** · Source : `access.log` · Confiance du LLM : 0.8

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| 15/Oct/2026:14:03:00 +0000 | Premier outil de scan détecté (gobuster/3.6) depuis 198.51.100.77. | access.log:L31 |
| 15/Oct/2026:14:03:05 +0000 | Requête gobuster vers /backup.sql, réponse HTTP 200 : fichier de sauvegarde accessible. | access.log:L39 |
| 15/Oct/2026:14:03:57 +0000 | Premier test d'injection SQL par sqlmap sur /products.php (id=1'). | access.log:L51 |
| 15/Oct/2026:14:04:12 +0000 | Injection UNION SELECT ciblant username et password de la table users, réponse HTTP 200. | access.log:L53 |
| 15/Oct/2026:14:04:20 +0000 | Injection UNION SELECT sur information_schema.tables, réponse HTTP 200 : énumération du schéma. | access.log:L54 |
| 15/Oct/2026:14:05:59 +0000 | Requête POST vers /uploads/, réponse HTTP 200. | access.log:L56 |
| 15/Oct/2026:14:06:11 +0000 | Appel de /uploads/cmd.php?c=id, réponse HTTP 200 : exécution de commande via le webshell. | access.log:L57 |
| 15/Oct/2026:14:06:31 +0000 | Appel de /uploads/cmd.php?c=cat /etc/passwd, réponse HTTP 200 : lecture de fichier système via le webshell. | access.log:L58 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `198.51.100.77` | access.log:L31 | ✅ vérifié |
| user_agent | `gobuster/3.6` | access.log:L31 | ✅ vérifié |
| user_agent | `sqlmap/1.7.2#stable (https://sqlmap.org)` | access.log:L51 | ✅ vérifié |
| user_agent | `Mozilla/5.0 (X11; Linux x86_64; rv:118.0) Gecko/20100101 Firefox/118.0` | access.log:L57, access.log:L58 | ✅ vérifié |
| fichier | `/uploads/cmd.php` | access.log:L57, access.log:L58 | ✅ vérifié |
| fichier | `/backup.sql` | access.log:L39 | ✅ vérifié |
| url | `/uploads/cmd.php?c=id` | access.log:L57 | ✅ vérifié |
| url | `/uploads/cmd.php?c=cat%20/etc/passwd` | access.log:L58 | ✅ vérifié |
| url | `/products.php?id=1%20UNION%20SELECT%201,username,password%20FROM%20users--` | access.log:L53 | ✅ vérifié |

### Techniques ATT&CK

- **T1595.003** Active Scanning: Wordlist Scanning (access.log:L31 (gobuster/3.6), access.log:L36 à access.log:L40 (/.git/config, /.env, /backup.zip, /backup.sql, /config.php.bak))
- **T1190** Exploit Public-Facing Application (access.log:L51 à access.log:L55 (injections SQL sqlmap sur /products.php))
- **T1505.003** Server Software Component: Web Shell (access.log:L57 (/uploads/cmd.php?c=id, HTTP 200), access.log:L58 (/uploads/cmd.php?c=cat /etc/passwd, HTTP 200))

### Recommandations

1. Isoler le serveur web, supprimer /uploads/cmd.php et analyser l'historique des processus lancés par le serveur web.
2. Évaluer la fuite de la table users et de /backup.sql, puis réinitialiser les identifiants exposés.
3. Corriger products.php avec des requêtes paramétrées, interdire l'exécution de PHP dans /uploads et bloquer 198.51.100.77.

## INC-3 – Trafic DNS suspect à longues étiquettes depuis 10.0.0.23 (exfiltration présumée)

Gravité : **elevee** · Source : `dns.log` · Confiance du LLM : 0.6

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| 15/Oct/2026 15:30:03 | Premières requêtes DNS depuis 10.0.0.23 vers t.exfil-demo.example.invalid, dont des requêtes à étiquettes longues. | dns.log:L26 |
| 15/Oct/2026 15:31:24 | Dernières requêtes de la séquence (48 requêtes au total : 38 de type A, 10 de type TXT ; 40 à étiquettes longues ; entropie moyenne 4,49). | dns.log:L65 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `10.0.0.23` | dns.log:L26 à dns.log:L65 | ❌ preuve ne contient pas la valeur |
| domaine | `t.exfil-demo.example.invalid` | dns.log:L26 à dns.log:L65 | ❌ preuve ne contient pas la valeur |

### Techniques ATT&CK

- **T1048.003** Exfiltration Over Unencrypted/Obfuscated Non-C2 Protocol (dns.log:L26 à dns.log:L65 (40 requêtes à étiquettes longues, entropie 4,49))
- **T1572** Protocol Tunneling (dns.log:L26 à dns.log:L65 (requêtes TXT et A vers un domaine unique, étiquettes longues))

### Recommandations

1. Identifier le processus à l'origine du trafic sur 10.0.0.23 et isoler l'hôte pour analyse.
2. Bloquer t.exfil-demo.example.invalid au résolveur DNS et alerter sur les requêtes TXT à étiquettes longues.
3. Vérifier auprès de l'équipe si ce test d'exfiltration est autorisé (domaine .invalid, nom exfil-demo) avant d'escalader.

## Liens entre incidents

Aucune preuve ne relie les trois incidents : INC-1 provient de 203.0.113.45, INC-2 de 198.51.100.77 et INC-3 part de 10.0.0.23, sans IP ni compte communs. Les horodatages ne sont pas comparables de façon fiable : auth.log n'indique ni année ni fuseau (Oct 15), access.log donne 2026 avec +0000, et dns.log n'indique pas de fuseau. Il n'est donc pas possible d'affirmer que l'exploitation web a précédé l'accès SSH ou que l'exfiltration DNS fait suite au webshell.

## Limites

- Les logs ne montrent pas le contenu des réponses HTTP : on ne sait pas si cmd.php a réellement renvoyé la sortie de id ou de /etc/passwd.
- Les données extraites par les injections UNION (table users) ne sont pas visibles ; l'exfiltration ou non des identifiants reste inconnue.
- Le contenu des commandes crontab (BEGIN/REPLACE/END EDIT) n'est pas journalisé ; la tâche planifiée et sa charge utile sont inconnues.
- Les logs n'indiquent pas si les commandes sudo ou la connexion sur deploy ont été vérifiées ou suivies d'autres actions (shell interactif, mouvements latéraux).
- Le contenu des requêtes DNS et leurs réponses ne sont pas journalisés : on ne peut pas confirmer les données transmises ni l'existence d'un canal de commande.
- Le domaine t.exfil-demo.example.invalid utilise le TLD réservé .invalid et un nom de démonstration ; une simulation autorisée est possible et doit être vérifiée.
- Les logs ne couvrent pas la période entre les événements ni les autres hôtes ; l'absence d'autres traces ne prouve pas l'absence d'activité.

## Validation automatique

50 contrôles, **5 en échec**.

| Contrôle | Statut | Détail |
|---|---|---|
| C3 IoC dans les logs | ❌ | INC-1 ip '203.0.113.45' : preuve ne contient pas la valeur |
| C3 IoC dans les logs | ❌ | INC-3 ip '10.0.0.23' : preuve ne contient pas la valeur |
| C3 IoC dans les logs | ❌ | INC-3 domaine 't.exfil-demo.example.invalid' : preuve ne contient pas la valeur |
| C4 références de lignes | ❌ | 50 références, invalides : ['INC-1 auth.log:L7 à auth.log:L63', 'INC-1 auth.log:L7 à auth.log:L63 (47 échecs SSH depuis 203.0.113.45)', 'INC-1 auth.log:L63 (connexion réussie sur deploy, méthode password)', 'INC-1 auth.log:L66 (création du compte support)', 'INC-1 auth.log:L67 (ajout de support au groupe sudo)', 'INC-1 auth.log:L70 (édition de la crontab de deploy)', 'INC-1 auth.log:L7 à auth.log:L63', 'INC-2 access.log:L31 (gobuster/3.6)', 'INC-2 access.log:L36 à access.log:L40 (/.git/config, /.env, /backup.zip, /backup.sql, /config.php.bak)', 'INC-2 access.log:L51 à access.log:L55 (injections SQL sqlmap sur /products.php)', 'INC-2 access.log:L57 (/uploads/cmd.php?c=id, HTTP 200)', 'INC-2 access.log:L58 (/uploads/cmd.php?c=cat /etc/passwd, HTTP 200)', 'INC-3 dns.log:L26 à dns.log:L65 (40 requêtes à étiquettes longues, entropie 4,49)', 'INC-3 dns.log:L26 à dns.log:L65 (requêtes TXT et A vers un domaine unique, étiquettes longues)', 'INC-3 dns.log:L26 à dns.log:L65', 'INC-3 dns.log:L26 à dns.log:L65'] |
| C7 heure / preuve | ❌ | INC-1 02:14:04 absente des lignes citées ['auth.log:L7 à auth.log:L63'] |

## Vérification humaine

Pour chaque affirmation clé du LLM : verdict **OK / corrigé / rejeté** et justification, en revenant aux lignes de log.

| # | Affirmation du LLM | Ligne(s) citée(s) | Verdict | Justification |
|---|---|---|---|---|
| G | Gravité globale : critique | – | *à remplir* |  |
| INC-1-gravite | INC-1 « Brute force SSH suivi d'une connexion réussie sur le compte deploy, puis création du compte support et modification de crontab » : gravité critique | – | *à remplir* |  |
| INC-1-E1 | Oct 15 02:14:04 – Début des échecs SSH depuis 203.0.113.45 (47 échecs au total) visant les comptes admin, deploy, root, ubuntu, postgres, user, entre autres. | auth.log:L7 à auth.log:L63 : `?` | *à remplir* |  |
| INC-1-E2 | Oct 15 02:16:12 – Connexion réussie par mot de passe sur le compte deploy depuis 203.0.113.45, après une série d'échecs. | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-1-E3 | Oct 15 02:17:40 – Exécution par deploy de sudo useradd -m -s /bin/bash support ; création du compte support (UID=1004, GID=1004, shell /bin/bash). | auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo`<br>auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1` | *à remplir* |  |
| INC-1-E4 | Oct 15 02:17:55 – Exécution par deploy de sudo usermod -aG sudo support : ajout du compte support au groupe sudo. | auth.log:L67 : `Oct 15 02:17:55 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo` | *à remplir* |  |
| INC-1-E5 | Oct 15 02:18:30 – Début d'édition de la crontab de deploy. | auth.log:L68 : `Oct 15 02:18:30 srv-web01 crontab[2503]: (deploy) BEGIN EDIT (deploy)` | *à remplir* |  |
| INC-1-E6 | Oct 15 02:18:41 – Remplacement de la crontab de deploy, puis fin d'édition à 02:18:41. | auth.log:L69 : `Oct 15 02:18:41 srv-web01 crontab[2503]: (deploy) REPLACE (deploy)`<br>auth.log:L70 : `Oct 15 02:18:41 srv-web01 crontab[2503]: (deploy) END EDIT (deploy)` | *à remplir* |  |
| INC-1-T1110 | ATT&CK T1110 Brute Force | auth.log:L7 à auth.log:L63 (47 échecs SSH depuis 203.0.113.45) : `?` | *à remplir* |  |
| INC-1-T1078 | ATT&CK T1078 Valid Accounts | auth.log:L63 (connexion réussie sur deploy, méthode password) : `?` | *à remplir* |  |
| INC-1-T1136.001 | ATT&CK T1136.001 Create Account: Local Account | auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo`<br>auth.log:L66 (création du compte support) : `?` | *à remplir* |  |
| INC-1-T1098 | ATT&CK T1098 Account Manipulation | auth.log:L67 (ajout de support au groupe sudo) : `?` | *à remplir* |  |
| INC-1-T1053.003 | ATT&CK T1053.003 Scheduled Task/Job: Cron | auth.log:L68 : `Oct 15 02:18:30 srv-web01 crontab[2503]: (deploy) BEGIN EDIT (deploy)`<br>auth.log:L69 : `Oct 15 02:18:41 srv-web01 crontab[2503]: (deploy) REPLACE (deploy)` | *à remplir* |  |
| INC-1-IOC1 | IoC ip : 203.0.113.45 | auth.log:L7 à auth.log:L63 : `?` | *à remplir* |  |
| INC-1-IOC2 | IoC compte : deploy | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro`<br>auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo` | *à remplir* |  |
| INC-1-IOC3 | IoC compte : support | auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1` | *à remplir* |  |
| INC-2-gravite | INC-2 « Scan web, injections SQL et exécution de commandes via webshell depuis 198.51.100.77 » : gravité critique | – | *à remplir* |  |
| INC-2-E1 | 15/Oct/2026:14:03:00 +0000 – Premier outil de scan détecté (gobuster/3.6) depuis 198.51.100.77. | access.log:L31 : `198.51.100.77 - - [15/Oct/2026:14:03:00 +0000] "GET /admin HTTP/1.1" 3` | *à remplir* |  |
| INC-2-E2 | 15/Oct/2026:14:03:05 +0000 – Requête gobuster vers /backup.sql, réponse HTTP 200 : fichier de sauvegarde accessible. | access.log:L39 : `198.51.100.77 - - [15/Oct/2026:14:03:05 +0000] "GET /backup.sql HTTP/1` | *à remplir* |  |
| INC-2-E3 | 15/Oct/2026:14:03:57 +0000 – Premier test d'injection SQL par sqlmap sur /products.php (id=1'). | access.log:L51 : `198.51.100.77 - - [15/Oct/2026:14:03:57 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-2-E4 | 15/Oct/2026:14:04:12 +0000 – Injection UNION SELECT ciblant username et password de la table users, réponse HTTP 200. | access.log:L53 : `198.51.100.77 - - [15/Oct/2026:14:04:12 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-2-E5 | 15/Oct/2026:14:04:20 +0000 – Injection UNION SELECT sur information_schema.tables, réponse HTTP 200 : énumération du schéma. | access.log:L54 : `198.51.100.77 - - [15/Oct/2026:14:04:20 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-2-E6 | 15/Oct/2026:14:05:59 +0000 – Requête POST vers /uploads/, réponse HTTP 200. | access.log:L56 : `198.51.100.77 - - [15/Oct/2026:14:05:59 +0000] "POST /uploads/ HTTP/1.` | *à remplir* |  |
| INC-2-E7 | 15/Oct/2026:14:06:11 +0000 – Appel de /uploads/cmd.php?c=id, réponse HTTP 200 : exécution de commande via le webshell. | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-E8 | 15/Oct/2026:14:06:31 +0000 – Appel de /uploads/cmd.php?c=cat /etc/passwd, réponse HTTP 200 : lecture de fichier système via le webshell. | access.log:L58 : `198.51.100.77 - - [15/Oct/2026:14:06:31 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-T1595.003 | ATT&CK T1595.003 Active Scanning: Wordlist Scanning | access.log:L31 (gobuster/3.6) : `?`<br>access.log:L36 à access.log:L40 (/.git/config, /.env, /backup.zip, /backup.sql, /config.php.bak) : `?` | *à remplir* |  |
| INC-2-T1190 | ATT&CK T1190 Exploit Public-Facing Application | access.log:L51 à access.log:L55 (injections SQL sqlmap sur /products.php) : `?` | *à remplir* |  |
| INC-2-T1505.003 | ATT&CK T1505.003 Server Software Component: Web Shell | access.log:L57 (/uploads/cmd.php?c=id, HTTP 200) : `?`<br>access.log:L58 (/uploads/cmd.php?c=cat /etc/passwd, HTTP 200) : `?` | *à remplir* |  |
| INC-2-IOC1 | IoC ip : 198.51.100.77 | access.log:L31 : `198.51.100.77 - - [15/Oct/2026:14:03:00 +0000] "GET /admin HTTP/1.1" 3` | *à remplir* |  |
| INC-2-IOC2 | IoC user_agent : gobuster/3.6 | access.log:L31 : `198.51.100.77 - - [15/Oct/2026:14:03:00 +0000] "GET /admin HTTP/1.1" 3` | *à remplir* |  |
| INC-2-IOC3 | IoC user_agent : sqlmap/1.7.2#stable (https://sqlmap.org) | access.log:L51 : `198.51.100.77 - - [15/Oct/2026:14:03:57 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-2-IOC4 | IoC user_agent : Mozilla/5.0 (X11; Linux x86_64; rv:118.0) Gecko/20100101 Firefox/118.0 | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c`<br>access.log:L58 : `198.51.100.77 - - [15/Oct/2026:14:06:31 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-IOC5 | IoC fichier : /uploads/cmd.php | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c`<br>access.log:L58 : `198.51.100.77 - - [15/Oct/2026:14:06:31 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-IOC6 | IoC fichier : /backup.sql | access.log:L39 : `198.51.100.77 - - [15/Oct/2026:14:03:05 +0000] "GET /backup.sql HTTP/1` | *à remplir* |  |
| INC-2-IOC7 | IoC url : /uploads/cmd.php?c=id | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-IOC8 | IoC url : /uploads/cmd.php?c=cat%20/etc/passwd | access.log:L58 : `198.51.100.77 - - [15/Oct/2026:14:06:31 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-IOC9 | IoC url : /products.php?id=1%20UNION%20SELECT%201,username,password%20FROM%20users-- | access.log:L53 : `198.51.100.77 - - [15/Oct/2026:14:04:12 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-3-gravite | INC-3 « Trafic DNS suspect à longues étiquettes depuis 10.0.0.23 (exfiltration présumée) » : gravité elevee | – | *à remplir* |  |
| INC-3-E1 | 15/Oct/2026 15:30:03 – Premières requêtes DNS depuis 10.0.0.23 vers t.exfil-demo.example.invalid, dont des requêtes à étiquettes longues. | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl` | *à remplir* |  |
| INC-3-E2 | 15/Oct/2026 15:31:24 – Dernières requêtes de la séquence (48 requêtes au total : 38 de type A, 10 de type TXT ; 40 à étiquettes longues ; entropie moyenne 4,49). | dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| INC-3-T1048.003 | ATT&CK T1048.003 Exfiltration Over Unencrypted/Obfuscated Non-C2 Protocol | dns.log:L26 à dns.log:L65 (40 requêtes à étiquettes longues, entropie 4,49) : `?` | *à remplir* |  |
| INC-3-T1572 | ATT&CK T1572 Protocol Tunneling | dns.log:L26 à dns.log:L65 (requêtes TXT et A vers un domaine unique, étiquettes longues) : `?` | *à remplir* |  |
| INC-3-IOC1 | IoC ip : 10.0.0.23 | dns.log:L26 à dns.log:L65 : `?` | *à remplir* |  |
| INC-3-IOC2 | IoC domaine : t.exfil-demo.example.invalid | dns.log:L26 à dns.log:L65 : `?` | *à remplir* |  |
| LIENS | Liens entre incidents : Aucune preuve ne relie les trois incidents : INC-1 provient de 203.0.113.45, INC-2 de 198.51.100.77 et INC-3 part de 10.0.0.23, sans IP ni compte communs. Les horodatages ne sont pas comparables de façon fiable : auth.log n'indique ni année ni fuseau (Oct 15), access.log donne 2026 avec +0000, et dns.log n'indique pas de fuseau. Il n'est donc pas possible d'affirmer que l'exploitation web a précédé l'accès SSH ou que l'exfiltration DNS fait suite au webshell. | – | *à remplir* |  |
