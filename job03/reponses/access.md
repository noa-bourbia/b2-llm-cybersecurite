# Réponse brute du LLM – access.log

Prompt système et gabarit : voir `lancer_job03.py`.

# Analyse access.log (L1-L64)

## 1. Comportements suspects

- **Énumération de chemins par gobuster.** 198.51.100.77 envoie 20 requêtes en 10 s (14:03:00-14:03:10) avec l'UA `gobuster/3.6` (L31-L50).
  - Chemins sensibles sondés : `/admin`, `/phpmyadmin/`, `/.git/config`, `/.env`, `/backup.*` (L31, L34, L36, L37, L38-L39).
  - Réponses 200 notables : `/backup.sql` 5840 o (L39), `/uploads/` (L43), `/robots.txt` (L47), `/admin/login.php` (L49).
  - `/.git/config` répond 403 (L36) et `/admin` répond 301 (L31).
- **Injection SQL par sqlmap.** Même IP, UA `sqlmap/1.7.2` (L51-L55) :
  - erreurs 500 sur `id=1'`, sur la tautologie et sur le test `SLEEP(5)` (L51, L52, L55) ;
  - `UNION SELECT … username,password FROM users` renvoie 200 (L53) ;
  - énumération `information_schema.tables` renvoie 200 (L54).
- **Possible dépôt d'un webshell.** Même IP, UA remplacé par Firefox :
  - `POST /uploads/` renvoie 200 (L56) ;
  - `/uploads/cmd.php?c=id` renvoie 200 (L57) ;
  - `/uploads/cmd.php?c=cat /etc/passwd` renvoie 200 pour 1840 o (L58).
- **Trafic de référence.** 192.0.2.10, .23 et .88 font une navigation banale (L1-L30, L59-L64). Aucun lien avec l'attaquant n'est visible.

## 2. Chronologie (UTC, 15/10/2026)

| Heure | Lignes | Événement |
|---|---|---|
| 09:11-10:08 | L1-L30 | Trafic normal (3 IP internes/documentation) |
| 14:03:00-14:03:10 | L31-L50 | Scan gobuster ; hits L39, L43, L47, L49 |
| 14:03:57-14:04:24 | L51-L55 | sqlmap sur `products.php?id=` ; UNION en 200 (L53-L54) |
| 14:05:59 | L56 | POST sur `/uploads/` (200, 312 o) |
| 14:06:11-14:06:31 | L57-L58 | Exécution de commandes via `cmd.php` |
| 14:09-14:24 | L59-L64 | Retour du trafic normal ; l'attaquant n'apparaît plus |

## 3. IoC

| Type | Valeur | Lignes |
|---|---|---|
| IP | 198.51.100.77 | L31-L58 |
| User-Agent | `gobuster/3.6` | L31-L50 |
| User-Agent | `sqlmap/1.7.2#stable` | L51-L55 |
| URI | `/uploads/cmd.php` (paramètre `c`) | L57-L58 |
| URI | `/backup.sql` (200) | L39 |
| Motif de requête | `UNION SELECT`, `information_schema`, `SLEEP(5)` | L53-L55 |

## 4. ATT&CK

| ID | Nom | Lignes | Certitude |
|---|---|---|---|
| T1595.003 | Active Scanning: Wordlist Scanning | L31-L50 | certain |
| T1190 | Exploit Public-Facing Application | L51-L55 | certain (tentatives) |
| T1505.003 | Server Software Component: Web Shell | L56-L58 | probable |
| T1059.004 | Command and Scripting Interpreter: Unix Shell | L57-L58 | probable |
| T1087.001 | Account Discovery: Local Account | L58 | probable |
| T1005 | Data from Local System | L39, L53 | incertain |

## 5. Règles Sigma

```yaml
title: Outils de scan/exploitation web par User-Agent
status: experimental
logsource:
  category: webserver
detection:
  selection:
    c-useragent|contains:
      - 'sqlmap'
      - 'gobuster'
  condition: selection
level: high
---
title: Accès à un script PHP dans un répertoire d'upload avec paramètre de commande
status: experimental
logsource:
  category: webserver
detection:
  selection:
    cs-method: 'GET'
    cs-uri-stem|contains: '/uploads/'
    cs-uri-stem|endswith: '.php'
    cs-uri-query|contains:
      - 'c='
      - 'cmd='
  condition: selection
level: critical
```

## 6. Ce que ces logs ne permettent PAS de savoir

- **Contenu du POST (L56).** Le corps de la requête n'est pas journalisé. Que `cmd.php` ait été créé par cet upload est une hypothèse, appuyée seulement par la succession L56 → L57.
- **Résultat de l'exécution.** Les 200 de L57-L58 montrent que le script a répondu, pas ce qu'il a retourné. La taille de 1840 o est compatible avec un `/etc/passwd`, mais c'est une hypothèse.
- **Succès de l'injection SQL.** Les 200 de L53-L54 ne prouvent pas l'extraction de données. Il faut comparer le corps des réponses aux journaux de la base.
- **Contenu de `backup.sql`.** Son téléchargement est probable (L39, 5840 o), mais son contenu et sa sensibilité restent inconnus.
- **Activité après L58.** Les logs ne montrent ni persistance, ni mouvement latéral, ni exfiltration. L'absence de ces traces ne prouve pas leur absence, faute de logs système, réseau sortant ou base de données.
- **Couverture temporelle.** Il y a un trou entre L30 (10:08) et L31 (14:03), et les logs ne disent pas si l'attaquant a agi avant.
- **Identité de l'attaquant.** L'IP peut être un relais. Le changement d'UA entre L55 et L56 laisse penser à un pilotage manuel, mais cela reste une hypothèse.
