# Rapport d'incident – triage automatisé des journaux du 14-15/10/2026

*Généré par `projet/pipeline.py` le 16/12/2026 12:17 · LLM : Claude (sonnet, abonnement) · 1 appel(s) · données FICTIVES.*

> Le LLM propose, l'humain valide : seuls les IoC marqués ✅ ont passé les contrôles automatiques ; la section « Vérification humaine » donne le verdict final.

## Résumé

Trois attaques distinctes sont observées. Une attaque par force brute SSH depuis 203.0.113.45 (47 échecs) aboutit à la connexion du compte « deploy », qui crée ensuite un compte « support » membre du groupe sudo et édite un fichier via un éditeur type crontab/visudo (compromission avérée). Une IP 198.51.100.77 effectue une reconnaissance web, des injections SQL, récupère backup.sql et exécute des commandes via un webshell /uploads/cmd.php (compromission avérée). Un client interne 10.0.0.23 présente un trafic DNS compatible avec de l'exfiltration/tunneling vers t.exfil-demo.example.invalid (élevée, sans preuve de succès). Aucun lien démontré entre les trois incidents.

**Gravité globale (LLM) : critique**

## INC-1 – Brute force SSH suivi de compromission du compte deploy et création d'un compte sudo « support »

Gravité : **critique** · Source : `auth.log` · Confiance du LLM : 0.9

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| Oct 15 02:14:04 | Début des échecs SSH depuis 203.0.113.45 ciblant de nombreux comptes (47 échecs au total) | auth.log:L7 |
| Oct 15 02:16:12 | Connexion SSH réussie par mot de passe du compte deploy depuis 203.0.113.45 après les échecs | auth.log:L63 |
| Oct 15 02:17:40 | deploy exécute sudo useradd pour créer le compte support (UID 1004, shell bash) | auth.log:L65, auth.log:L66 |
| Oct 15 02:17:55 | deploy ajoute support au groupe sudo | auth.log:L67 |
| Oct 15 02:18:30 | Session d'édition (BEGIN/REPLACE/END EDIT) par deploy, nature du fichier modifié non précisée | auth.log:L68, auth.log:L69, auth.log:L70 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `203.0.113.45` | auth.log:L7, auth.log:L63 | ✅ vérifié |
| compte | `deploy` | auth.log:L63, auth.log:L65 | ✅ vérifié |
| compte | `support` | auth.log:L66, auth.log:L67 | ✅ vérifié |

### Techniques ATT&CK

- **T1110** Brute Force (auth.log:L7, auth.log:L63)
- **T1078** Valid Accounts (auth.log:L63)
- **T1136.001** Create Account: Local Account (auth.log:L65, auth.log:L66)
- **T1021.004** Remote Services: SSH (auth.log:L63)

### Recommandations

1. Isoler l'hôte et désactiver le compte deploy après réinitialisation de ses identifiants
2. Supprimer le compte support et auditer sudoers et crontabs modifiés à 02:18
3. Bloquer 203.0.113.45 et imposer l'authentification SSH par clé uniquement

## INC-2 – Reconnaissance web, injection SQL et webshell sur le serveur web

Gravité : **critique** · Source : `access.log` · Confiance du LLM : 0.85

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| 15/Oct/2026:14:03:00 +0000 | 198.51.100.77 démarre le scan avec gobuster et recherche de fichiers sensibles (.git/config 403, .env 404, backup.sql 200) | access.log:L36, access.log:L37, access.log:L38, access.log:L39, access.log:L40 |
| 15/Oct/2026 | Injections SQL (UNION SELECT 200, SLEEP 500) sur products.php, outil sqlmap détecté | access.log:L54, access.log:L55 |
| 15/Oct/2026 | POST sur /uploads/ (200) suivi d'appels au webshell cmd.php exécutant id et cat /etc/passwd (200) | access.log:L56, access.log:L57, access.log:L58 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `198.51.100.77` | access.log:L36, access.log:L57 | ✅ vérifié |
| user_agent | `gobuster/3.6` | access.log:L36 | ✅ vérifié |
| user_agent | `sqlmap/1.7.2#stable (https://sqlmap.org)` | access.log:L54 | ✅ vérifié |
| url | `/uploads/cmd.php?c=id` | access.log:L57 | ✅ vérifié |
| url | `/uploads/cmd.php?c=cat%20/etc/passwd` | access.log:L58 | ✅ vérifié |
| url | `/backup.sql` | access.log:L39 | ✅ vérifié |
| url | `/products.php?id=1%20UNION%20SELECT%201,table_name,3%20FROM%20information_schema.tables--` | access.log:L54 | ✅ vérifié |
| fichier | `cmd.php` | access.log:L57 | ✅ vérifié |

### Techniques ATT&CK

- **T1595** Active Scanning (access.log:L36, access.log:L37)
- **T1190** Exploit Public-Facing Application (access.log:L54, access.log:L55)
- **T1505.003** Server Software Component: Web Shell (access.log:L56, access.log:L57)
- **T1059** Command and Scripting Interpreter (access.log:L57, access.log:L58)

### Recommandations

1. Isoler le serveur web, supprimer cmd.php et analyser le répertoire uploads
2. Retirer backup.sql de la racine web et considérer son contenu comme compromis
3. Corriger l'injection SQL, bloquer 198.51.100.77 et restreindre l'upload

## INC-3 – Tunneling/exfiltration DNS depuis 10.0.0.23

Gravité : **elevee** · Source : `dns.log` · Confiance du LLM : 0.7

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| 15/Oct/2026 15:30:03 | 10.0.0.23 émet 48 requêtes dont 40 à label long vers t.exfil-demo.example.invalid, avec 10 requêtes TXT et entropie moyenne de 4,49 | dns.log:L26, dns.log:L65 |
| 15/Oct/2026 15:31:24 | Fin de l'activité observée | dns.log:L65 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `10.0.0.23` | dns.log:L26 | ✅ vérifié |
| domaine | `t.exfil-demo.example.invalid` | dns.log:L26, dns.log:L65 | ✅ vérifié |

### Techniques ATT&CK

- **T1048** Exfiltration Over Alternative Protocol (dns.log:L26, dns.log:L65)
- **T1071.004** Application Layer Protocol: DNS (dns.log:L26, dns.log:L65)

### Recommandations

1. Isoler 10.0.0.23 et réaliser une analyse forensique du poste
2. Bloquer le domaine t.exfil-demo.example.invalid au niveau du résolveur DNS
3. Déterminer les données accessibles à ce poste et évaluer la fuite

## Liens entre incidents

Aucune preuve ne relie les trois incidents : IP sources, systèmes et horaires distincts (auth.log le 15 Oct vers 02h, access.log vers 14h, dns.log vers 15h30). Un lien éventuel (ex. serveur web compromis puis poste 10.0.0.23) reste une hypothèse non démontrée par ces logs.

## Limites

- Les logs ne montrent pas le contenu du fichier édité à 02:18 ni la finalité du compte support
- Le contenu exfiltré via DNS et la réponse des serveurs DNS ne sont pas visibles
- Aucune preuve de la nature du téléchargement de backup.sql au-delà du code 200 ni de l'origine du fichier cmd.php uploadé
- Le lien entre 10.0.0.23 et les autres hôtes n'est pas établi, ni si les logs proviennent du même système

## Validation automatique

43 contrôles, **3 en échec**.

| Contrôle | Statut | Détail |
|---|---|---|
| C7 heure / preuve | ❌ | INC-2 14:03:00 absente des lignes citées ['access.log:L36', 'access.log:L37', 'access.log:L38', 'access.log:L39', 'access.log:L40'] |
| C7 heure / preuve | ❌ | INC-2 « 15/Oct/2026 » : heure imprécise (pas de hh:mm:ss) |
| C7 heure / preuve | ❌ | INC-2 « 15/Oct/2026 » : heure imprécise (pas de hh:mm:ss) |

## Vérification humaine

Pour chaque affirmation clé du LLM : verdict **OK / corrigé / rejeté** et justification, en revenant aux lignes de log.

| # | Affirmation du LLM | Ligne(s) citée(s) | Verdict | Justification |
|---|---|---|---|---|
| G | Gravité globale : critique | – | *à remplir* |  |
| INC-1-gravite | INC-1 « Brute force SSH suivi de compromission du compte deploy et création d'un compte sudo « support » » : gravité critique | – | *à remplir* |  |
| INC-1-E1 | Oct 15 02:14:04 – Début des échecs SSH depuis 203.0.113.45 ciblant de nombreux comptes (47 échecs au total) | auth.log:L7 : `Oct 15 02:14:04 srv-web01 sshd[2401]: Failed password for invalid user` | *à remplir* |  |
| INC-1-E2 | Oct 15 02:16:12 – Connexion SSH réussie par mot de passe du compte deploy depuis 203.0.113.45 après les échecs | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-1-E3 | Oct 15 02:17:40 – deploy exécute sudo useradd pour créer le compte support (UID 1004, shell bash) | auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo`<br>auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1` | *à remplir* |  |
| INC-1-E4 | Oct 15 02:17:55 – deploy ajoute support au groupe sudo | auth.log:L67 : `Oct 15 02:17:55 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo` | *à remplir* |  |
| INC-1-E5 | Oct 15 02:18:30 – Session d'édition (BEGIN/REPLACE/END EDIT) par deploy, nature du fichier modifié non précisée | auth.log:L68 : `Oct 15 02:18:30 srv-web01 crontab[2503]: (deploy) BEGIN EDIT (deploy)`<br>auth.log:L69 : `Oct 15 02:18:41 srv-web01 crontab[2503]: (deploy) REPLACE (deploy)` | *à remplir* |  |
| INC-1-T1110 | ATT&CK T1110 Brute Force | auth.log:L7 : `Oct 15 02:14:04 srv-web01 sshd[2401]: Failed password for invalid user`<br>auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-1-T1078 | ATT&CK T1078 Valid Accounts | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-1-T1136.001 | ATT&CK T1136.001 Create Account: Local Account | auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo`<br>auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1` | *à remplir* |  |
| INC-1-T1021.004 | ATT&CK T1021.004 Remote Services: SSH | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | *à remplir* |  |
| INC-2-gravite | INC-2 « Reconnaissance web, injection SQL et webshell sur le serveur web » : gravité critique | – | *à remplir* |  |
| INC-2-E1 | 15/Oct/2026:14:03:00 +0000 – 198.51.100.77 démarre le scan avec gobuster et recherche de fichiers sensibles (.git/config 403, .env 404, backup.sql 200) | access.log:L36 : `198.51.100.77 - - [15/Oct/2026:14:03:02 +0000] "GET /.git/config HTTP/`<br>access.log:L37 : `198.51.100.77 - - [15/Oct/2026:14:03:03 +0000] "GET /.env HTTP/1.1" 40` | *à remplir* |  |
| INC-2-E2 | 15/Oct/2026 – Injections SQL (UNION SELECT 200, SLEEP 500) sur products.php, outil sqlmap détecté | access.log:L54 : `198.51.100.77 - - [15/Oct/2026:14:04:20 +0000] "GET /products.php?id=1`<br>access.log:L55 : `198.51.100.77 - - [15/Oct/2026:14:04:24 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-2-E3 | 15/Oct/2026 – POST sur /uploads/ (200) suivi d'appels au webshell cmd.php exécutant id et cat /etc/passwd (200) | access.log:L56 : `198.51.100.77 - - [15/Oct/2026:14:05:59 +0000] "POST /uploads/ HTTP/1.`<br>access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-T1595 | ATT&CK T1595 Active Scanning | access.log:L36 : `198.51.100.77 - - [15/Oct/2026:14:03:02 +0000] "GET /.git/config HTTP/`<br>access.log:L37 : `198.51.100.77 - - [15/Oct/2026:14:03:03 +0000] "GET /.env HTTP/1.1" 40` | *à remplir* |  |
| INC-2-T1190 | ATT&CK T1190 Exploit Public-Facing Application | access.log:L54 : `198.51.100.77 - - [15/Oct/2026:14:04:20 +0000] "GET /products.php?id=1`<br>access.log:L55 : `198.51.100.77 - - [15/Oct/2026:14:04:24 +0000] "GET /products.php?id=1` | *à remplir* |  |
| INC-2-T1505.003 | ATT&CK T1505.003 Server Software Component: Web Shell | access.log:L56 : `198.51.100.77 - - [15/Oct/2026:14:05:59 +0000] "POST /uploads/ HTTP/1.`<br>access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-2-T1059 | ATT&CK T1059 Command and Scripting Interpreter | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c`<br>access.log:L58 : `198.51.100.77 - - [15/Oct/2026:14:06:31 +0000] "GET /uploads/cmd.php?c` | *à remplir* |  |
| INC-3-gravite | INC-3 « Tunneling/exfiltration DNS depuis 10.0.0.23 » : gravité elevee | – | *à remplir* |  |
| INC-3-E1 | 15/Oct/2026 15:30:03 – 10.0.0.23 émet 48 requêtes dont 40 à label long vers t.exfil-demo.example.invalid, avec 10 requêtes TXT et entropie moyenne de 4,49 | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| INC-3-E2 | 15/Oct/2026 15:31:24 – Fin de l'activité observée | dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| INC-3-T1048 | ATT&CK T1048 Exfiltration Over Alternative Protocol | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| INC-3-T1071.004 | ATT&CK T1071.004 Application Layer Protocol: DNS | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | *à remplir* |  |
| LIENS | Liens entre incidents : Aucune preuve ne relie les trois incidents : IP sources, systèmes et horaires distincts (auth.log le 15 Oct vers 02h, access.log vers 14h, dns.log vers 15h30). Un lien éventuel (ex. serveur web compromis puis poste 10.0.0.23) reste une hypothèse non démontrée par ces logs. | – | *à remplir* |  |
