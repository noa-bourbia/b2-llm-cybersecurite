# Rapport d'incident – triage automatisé des journaux du 14-15/10/2026

*Généré par `projet/pipeline.py` le 16/12/2026 12:22 · LLM : Claude (sonnet, abonnement) · 1 appel(s) · données FICTIVES.*

> Le LLM propose, l'humain valide : seuls les IoC marqués ✅ ont passé les contrôles automatiques ; la section « Vérification humaine » donne le verdict final.

## Résumé

Trois incidents distincts ont été identifiés. Sur auth.log, un brute force SSH depuis 203.0.113.45 a abouti à une connexion réussie sur le compte deploy, suivie de la création d'un compte 'support' ajouté au groupe sudo et d'une modification de crontab : compromission avérée avec persistance. Sur access.log, 198.51.100.77 a réalisé une énumération (gobuster), des injections SQL (sqlmap) puis l'exécution de commandes via un webshell /uploads/cmd.php : compromission avérée du serveur web. Sur dns.log, le client interne 10.0.0.23 présente un schéma compatible avec une exfiltration/tunnel DNS vers t.exfil-demo.example.invalid (attaque crédible, succès non démontré). Aucune preuve ne relie formellement ces incidents entre eux.

**Gravité globale (LLM) : critique**

## INC-1 – Brute force SSH réussi sur le compte deploy puis persistance (compte support, crontab)

Gravité : **critique** · Source : `auth.log` · Confiance du LLM : 0.9

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| Oct 15 02:14:04 | Début des échecs SSH depuis 203.0.113.45 (47 échecs au total sur 12 comptes ciblés, jusqu'à 02:16:12) | auth.log:L7 |
| Oct 15 02:16:12 | Connexion SSH réussie par mot de passe sur le compte deploy depuis 203.0.113.45 après les échecs | auth.log:L63 |
| Oct 15 02:17:40 | deploy exécute via sudo useradd pour créer le compte support (UID 1004, shell /bin/bash) | auth.log:L65, auth.log:L66 |
| Oct 15 02:17:55 | deploy ajoute support au groupe sudo via usermod | auth.log:L67 |
| Oct 15 02:18:30 | Édition puis remplacement de la crontab de deploy (02:18:41) | auth.log:L68, auth.log:L69, auth.log:L70 |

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
- **T1053.003** Scheduled Task/Job: Cron (auth.log:L68, auth.log:L69, auth.log:L70)

### Recommandations

1. Isoler le serveur, désactiver deploy et support, bloquer 203.0.113.45, réinitialiser les identifiants, inspecter le contenu de la crontab deploy et les clés SSH.
2. Désactiver l'authentification SSH par mot de passe, imposer les clés, déployer fail2ban et restreindre sudo.

## INC-2 – Reconnaissance web, injection SQL et webshell sur le serveur web

Gravité : **critique** · Source : `access.log` · Confiance du LLM : 0.85

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| 15/Oct/2026:14:03:00 +0000 | Début du scan par gobuster/3.6 depuis 198.51.100.77 | access.log:L31 |
| 15/Oct/2026:14:03:05 +0000 | /backup.sql renvoie 200 (fichier sensible potentiellement exposé) ; /.git/config en 403 | access.log:L39, access.log:L36 |
| 15/Oct/2026:14:03:57 +0000 | Injections SQL sqlmap : erreurs 500 puis UNION SELECT en 200 sur users et information_schema | access.log:L51, access.log:L52, access.log:L53, access.log:L54, access.log:L55 |
| 15/Oct/2026:14:05:59 +0000 | Accès à /uploads/ avec un User-Agent Firefox (200) | access.log:L56 |
| 15/Oct/2026:14:06:11 +0000 | Exécution de commandes via /uploads/cmd.php (id, puis cat /etc/passwd), réponses 200 | access.log:L57, access.log:L58 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `198.51.100.77` | access.log:L31, access.log:L57 | ✅ vérifié |
| user_agent | `gobuster/3.6` | access.log:L31 | ✅ vérifié |
| user_agent | `sqlmap/1.7.2#stable (https://sqlmap.org)` | access.log:L51 | ✅ vérifié |
| user_agent | `Mozilla/5.0 (X11; Linux x86_64; rv:118.0) Gecko/20100101 Firefox/118.0` | access.log:L56, access.log:L57 | ✅ vérifié |
| url | `/uploads/cmd.php?c=id` | access.log:L57 | ✅ vérifié |
| url | `/uploads/cmd.php?c=cat%20/etc/passwd` | access.log:L58 | ✅ vérifié |
| url | `/products.php?id=1%20UNION%20SELECT%201,username,password%20FROM%20users--` | access.log:L53 | ✅ vérifié |
| fichier | `/backup.sql` | access.log:L39 | ✅ vérifié |
| fichier | `/uploads/cmd.php` | access.log:L57 | ✅ vérifié |

### Techniques ATT&CK

- **T1595.003** Active Scanning: Wordlist Scanning (access.log:L31, access.log:L36, access.log:L40)
- **T1190** Exploit Public-Facing Application (access.log:L51, access.log:L53)
- **T1505.003** Server Software Component: Web Shell (access.log:L57)
- **T1059** Command and Scripting Interpreter (access.log:L57, access.log:L58)

### Recommandations

1. Isoler le serveur web, supprimer /uploads/cmd.php après préservation des preuves, analyser le mode de dépôt du webshell et bloquer 198.51.100.77.
2. Retirer backup.sql de la racine web, corriger products.php (requêtes paramétrées), rotation des mots de passe de la table users, interdire l'exécution PHP dans /uploads.

## INC-3 – Tunneling/exfiltration DNS probable depuis 10.0.0.23

Gravité : **elevee** · Source : `dns.log` · Confiance du LLM : 0.7

### Chronologie

| Heure | Événement | Preuves |
|---|---|---|
| 15/Oct/2026 15:30:03 | Début des requêtes suspectes de 10.0.0.23 : 48 requêtes dont 40 à label long vers t.exfil-demo.example.invalid, 10 TXT, entropie moyenne 4.49 | dns.log:L26 |
| 15/Oct/2026 15:31:24 | Dernière requête suspecte observée | dns.log:L65 |

### IoC

| Type | Valeur | Preuves | Contrôle auto |
|---|---|---|---|
| ip | `10.0.0.23` | dns.log:L26, dns.log:L65 | ✅ vérifié |
| domaine | `t.exfil-demo.example.invalid` | dns.log:L26, dns.log:L65 | ✅ vérifié |

### Techniques ATT&CK

- **T1048** Exfiltration Over Alternative Protocol (dns.log:L26, dns.log:L65)
- **T1071.004** Application Layer Protocol: DNS (dns.log:L26, dns.log:L65)

### Recommandations

1. Isoler l'hôte 10.0.0.23, bloquer t.exfil-demo.example.invalid au résolveur DNS et analyser l'hôte (processus, malware) pour déterminer les données exfiltrées.

## Liens entre incidents

Aucune preuve ne relie les trois incidents : IP sources différentes (203.0.113.45, 198.51.100.77, 10.0.0.23), journaux et dates distincts (02:14 vs 14:03 vs 15:30). Une campagne coordonnée ou un pivot depuis le serveur web vers le client DNS interne est possible mais non démontré.

## Limites

- Pas de contenu des requêtes DNS décodé : la nature et le volume des données exfiltrées sont inconnus.
- Le contenu de la crontab de deploy et les actions exécutées après la connexion ne sont pas visibles.
- Le mode de dépôt du webshell /uploads/cmd.php n'est pas visible dans les indicateurs, ni le contenu des réponses (backup.sql, UNION SELECT).
- Aucun lien établi entre 10.0.0.23 et les serveurs compromis ; l'intégralité des lignes brutes n'a pas été examinée, seulement des indicateurs.

## Validation automatique

46 contrôles, **0 en échec**.

| Contrôle | Statut | Détail |
|---|---|---|
| tous | ✅ | aucun échec |

## Vérification humaine

Pour chaque affirmation clé du LLM : verdict **OK / corrigé / rejeté** et justification, en revenant aux lignes de log.

| # | Affirmation du LLM | Ligne(s) citée(s) | Verdict | Justification |
|---|---|---|---|---|
| G | Gravité globale : critique | – | OK | Deux compromissions avérées (accès SSH obtenu L63, commandes exécutées L57-L58). |
| INC-1-gravite | INC-1 « Brute force SSH réussi sur le compte deploy puis persistance (compte support, crontab) » : gravité critique | – | OK | Connexion réussie L63 puis compte sudo créé L65-L67 : compromission avérée. |
| INC-1-E1 | Oct 15 02:14:04 – Début des échecs SSH depuis 203.0.113.45 (47 échecs au total sur 12 comptes ciblés, jusqu'à 02:16:12) | auth.log:L7 : `Oct 15 02:14:04 srv-web01 sshd[2401]: Failed password for invalid user` | corrigé | 47 échecs : exact (46 en L7-L61 + L62), mais le dernier échec est à 02:16:09 (L62) ; 02:16:12 est l'heure du SUCCÈS (L63). |
| INC-1-E2 | Oct 15 02:16:12 – Connexion SSH réussie par mot de passe sur le compte deploy depuis 203.0.113.45 après les échecs | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | OK | L63 : « Accepted password for deploy from 203.0.113.45 ». |
| INC-1-E3 | Oct 15 02:17:40 – deploy exécute via sudo useradd pour créer le compte support (UID 1004, shell /bin/bash) | auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo`<br>auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1` | OK | L65 (sudo useradd) et L66 (UID 1004, /bin/bash). |
| INC-1-E4 | Oct 15 02:17:55 – deploy ajoute support au groupe sudo via usermod | auth.log:L67 : `Oct 15 02:17:55 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo` | OK | L67 : usermod -aG sudo support. |
| INC-1-E5 | Oct 15 02:18:30 – Édition puis remplacement de la crontab de deploy (02:18:41) | auth.log:L68 : `Oct 15 02:18:30 srv-web01 crontab[2503]: (deploy) BEGIN EDIT (deploy)`<br>auth.log:L69 : `Oct 15 02:18:41 srv-web01 crontab[2503]: (deploy) REPLACE (deploy)` | OK | L68-L70 : crontab[2503] BEGIN EDIT / REPLACE / END EDIT. Contenu inconnu, à récupérer sur la machine. |
| INC-1-T1110 | ATT&CK T1110 Brute Force | auth.log:L7 : `Oct 15 02:14:04 srv-web01 sshd[2401]: Failed password for invalid user`<br>auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | corrigé | Juste mais trop générique : 12 comptes visés en boucle (~4 essais chacun) → T1110.003 Password Spraying (ou T1110.001). |
| INC-1-T1078 | ATT&CK T1078 Valid Accounts | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | corrigé | Préciser T1078.003 Local Accounts (compte local deploy). |
| INC-1-T1136.001 | ATT&CK T1136.001 Create Account: Local Account | auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo`<br>auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1` | OK | L65-L66. |
| INC-1-T1053.003 | ATT&CK T1053.003 Scheduled Task/Job: Cron | auth.log:L68 : `Oct 15 02:18:30 srv-web01 crontab[2503]: (deploy) BEGIN EDIT (deploy)`<br>auth.log:L69 : `Oct 15 02:18:41 srv-web01 crontab[2503]: (deploy) REPLACE (deploy)` | OK | L68-L70. Absente de la v1 : voir README, erreur n°1. |
| INC-1-IOC1 | IoC ip : 203.0.113.45 | auth.log:L7 : `Oct 15 02:14:04 srv-web01 sshd[2401]: Failed password for invalid user`<br>auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro` | OK | Présente L7-L63. |
| INC-1-IOC2 | IoC compte : deploy | auth.log:L63 : `Oct 15 02:16:12 srv-web01 sshd[2471]: Accepted password for deploy fro`<br>auth.log:L65 : `Oct 15 02:17:40 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo` | OK | Compte compromis : à désactiver, pas à « bloquer » partout (compte légitime de déploiement). |
| INC-1-IOC3 | IoC compte : support | auth.log:L66 : `Oct 15 02:17:40 srv-web01 useradd[2490]: new user: name=support, UID=1`<br>auth.log:L67 : `Oct 15 02:17:55 srv-web01 sudo:   deploy : TTY=pts/1 ; PWD=/home/deplo` | OK | Compte créé par l'attaquant L66. |
| INC-2-gravite | INC-2 « Reconnaissance web, injection SQL et webshell sur le serveur web » : gravité critique | – | OK | Commandes exécutées sur le serveur (L57-L58, 200). |
| INC-2-E1 | 15/Oct/2026:14:03:00 +0000 – Début du scan par gobuster/3.6 depuis 198.51.100.77 | access.log:L31 : `198.51.100.77 - - [15/Oct/2026:14:03:00 +0000] "GET /admin HTTP/1.1" 3` | OK | L31 : 14:03:00, gobuster/3.6. |
| INC-2-E2 | 15/Oct/2026:14:03:05 +0000 – /backup.sql renvoie 200 (fichier sensible potentiellement exposé) ; /.git/config en 403 | access.log:L39 : `198.51.100.77 - - [15/Oct/2026:14:03:05 +0000] "GET /backup.sql HTTP/1`<br>access.log:L36 : `198.51.100.77 - - [15/Oct/2026:14:03:02 +0000] "GET /.git/config HTTP/` | OK | L39 (200, 5840 o) et L36 (403). |
| INC-2-E3 | 15/Oct/2026:14:03:57 +0000 – Injections SQL sqlmap : erreurs 500 puis UNION SELECT en 200 sur users et information_schema | access.log:L51 : `198.51.100.77 - - [15/Oct/2026:14:03:57 +0000] "GET /products.php?id=1`<br>access.log:L52 : `198.51.100.77 - - [15/Oct/2026:14:04:05 +0000] "GET /products.php?id=1` | OK | L51-L55 ; L53 (UNION SELECT username,password FROM users → 200) est la plus grave. Absente de la v2 : voir README, erreur n°2. |
| INC-2-E4 | 15/Oct/2026:14:05:59 +0000 – Accès à /uploads/ avec un User-Agent Firefox (200) | access.log:L56 : `198.51.100.77 - - [15/Oct/2026:14:05:59 +0000] "POST /uploads/ HTTP/1.` | corrigé | Ce n'est pas un simple « accès » : c'est un POST /uploads/ (L56, 200, 312 o), dépôt probable de cmd.php 12 s avant son premier appel. |
| INC-2-E5 | 15/Oct/2026:14:06:11 +0000 – Exécution de commandes via /uploads/cmd.php (id, puis cat /etc/passwd), réponses 200 | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c`<br>access.log:L58 : `198.51.100.77 - - [15/Oct/2026:14:06:31 +0000] "GET /uploads/cmd.php?c` | OK | L57-L58. |
| INC-2-T1595.003 | ATT&CK T1595.003 Active Scanning: Wordlist Scanning | access.log:L31 : `198.51.100.77 - - [15/Oct/2026:14:03:00 +0000] "GET /admin HTTP/1.1" 3`<br>access.log:L36 : `198.51.100.77 - - [15/Oct/2026:14:03:02 +0000] "GET /.git/config HTTP/` | OK | L31-L50 : 20 requêtes gobuster en 10 s. |
| INC-2-T1190 | ATT&CK T1190 Exploit Public-Facing Application | access.log:L51 : `198.51.100.77 - - [15/Oct/2026:14:03:57 +0000] "GET /products.php?id=1`<br>access.log:L53 : `198.51.100.77 - - [15/Oct/2026:14:04:12 +0000] "GET /products.php?id=1` | OK | L51-L55. |
| INC-2-T1505.003 | ATT&CK T1505.003 Server Software Component: Web Shell | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | OK | L56-L58. |
| INC-2-T1059 | ATT&CK T1059 Command and Scripting Interpreter | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c`<br>access.log:L58 : `198.51.100.77 - - [15/Oct/2026:14:06:31 +0000] "GET /uploads/cmd.php?c` | corrigé | Préciser T1059.004 Unix Shell (commandes id, cat). |
| INC-2-IOC1 | IoC ip : 198.51.100.77 | access.log:L31 : `198.51.100.77 - - [15/Oct/2026:14:03:00 +0000] "GET /admin HTTP/1.1" 3`<br>access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | OK | Présente L31-L58. |
| INC-2-IOC2 | IoC user_agent : gobuster/3.6 | access.log:L31 : `198.51.100.77 - - [15/Oct/2026:14:03:00 +0000] "GET /admin HTTP/1.1" 3` | OK | L31-L50 (indicateur faible : un User-Agent se change). |
| INC-2-IOC3 | IoC user_agent : sqlmap/1.7.2#stable (https://sqlmap.org) | access.log:L51 : `198.51.100.77 - - [15/Oct/2026:14:03:57 +0000] "GET /products.php?id=1` | OK | L51-L55 (même réserve). |
| INC-2-IOC4 | IoC user_agent : Mozilla/5.0 (X11; Linux x86_64; rv:118.0) Gecko/20100101 Firefox/118.0 | access.log:L56 : `198.51.100.77 - - [15/Oct/2026:14:05:59 +0000] "POST /uploads/ HTTP/1.`<br>access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | rejeté | Ce User-Agent Firefox est aussi celui de TOUS les visiteurs légitimes (192.0.2.10, .23, .88, L1-L30). Le bloquer couperait le site. Le contrôle automatique C3 l'a validé, car il est bien dans les logs : voir README, erreur n°4. |
| INC-2-IOC5 | IoC url : /uploads/cmd.php?c=id | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | OK | L57. |
| INC-2-IOC6 | IoC url : /uploads/cmd.php?c=cat%20/etc/passwd | access.log:L58 : `198.51.100.77 - - [15/Oct/2026:14:06:31 +0000] "GET /uploads/cmd.php?c` | OK | L58. |
| INC-2-IOC7 | IoC url : /products.php?id=1%20UNION%20SELECT%201,username,password%20FROM%20users-- | access.log:L53 : `198.51.100.77 - - [15/Oct/2026:14:04:12 +0000] "GET /products.php?id=1` | OK | L53. |
| INC-2-IOC8 | IoC fichier : /backup.sql | access.log:L39 : `198.51.100.77 - - [15/Oct/2026:14:03:05 +0000] "GET /backup.sql HTTP/1` | corrigé | Pas un IoC de l'attaquant mais une ressource exposée du serveur : à retirer du web, pas à rechercher ailleurs. |
| INC-2-IOC9 | IoC fichier : /uploads/cmd.php | access.log:L57 : `198.51.100.77 - - [15/Oct/2026:14:06:11 +0000] "GET /uploads/cmd.php?c` | OK | Webshell, à conserver pour analyse puis supprimer. |
| INC-3-gravite | INC-3 « Tunneling/exfiltration DNS probable depuis 10.0.0.23 » : gravité elevee | – | OK | Élevée et non critique : aucun log ne prouve que les données sont sorties (pas de réponses DNS). |
| INC-3-E1 | 15/Oct/2026 15:30:03 – Début des requêtes suspectes de 10.0.0.23 : 48 requêtes dont 40 à label long vers t.exfil-demo.example.invalid, 10 TXT, entropie moyenne 4.49 | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl` | OK | 48 = 8 requêtes normales + 40 suspectes ; 10 TXT ; entropie 4,49 (recalculée au job 03). |
| INC-3-E2 | 15/Oct/2026 15:31:24 – Dernière requête suspecte observée | dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | OK | L65 : 15:31:24. |
| INC-3-T1048 | ATT&CK T1048 Exfiltration Over Alternative Protocol | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | corrigé | Préciser T1048.003 (exfiltration par protocole non chiffré, non C2). |
| INC-3-T1071.004 | ATT&CK T1071.004 Application Layer Protocol: DNS | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | OK | Canal DNS ; exfiltration et C2 indiscernables ici. |
| INC-3-IOC1 | IoC ip : 10.0.0.23 | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | OK | Hôte INTERNE : à isoler, pas à bloquer en entrée. |
| INC-3-IOC2 | IoC domaine : t.exfil-demo.example.invalid | dns.log:L26 : `15/Oct/2026 15:30:03 client=10.0.0.23 query=ahejcxj3ictxcwnpgw2jpkl2bl`<br>dns.log:L65 : `15/Oct/2026 15:31:24 client=10.0.0.23 query=ptc4qwf4hpnw3kinndwrkussrg` | OK | L26-L65. |
| LIENS | Liens entre incidents : Aucune preuve ne relie les trois incidents : IP sources différentes (203.0.113.45, 198.51.100.77, 10.0.0.23), journaux et dates distincts (02:14 vs 14:03 vs 15:30). Une campagne coordonnée ou un pivot depuis le serveur web vers le client DNS interne est possible mais non démontré. | – | OK | Rien dans les logs ne relie les 3 incidents (IP, heures, systèmes différents) ; le LLM n'invente pas de lien. |

*Vérification proposée par Claude (assistant de code) en relisant chaque ligne citée, à confirmer ou modifier par le binôme avant le rendu.*
