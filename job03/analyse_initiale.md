# Analyse initiale, AVANT le LLM

> Deux parties : **mes constats** (dictés par moi, Noa, avant de lire l'analyse du LLM), puis une analyse détaillée rédigée par Claude dans le rôle de l'assistant de code (pas le LLM testé), faite ligne à ligne sans LLM, qui sert de référence.

## Mes constats, avant le LLM (Noa, 16/12/2026)

Dictés à chaud après lecture d'extraits des trois logs, sans l'analyse du LLM (mes mots ; le point 3 est corrigé après vérification, la version d'origine reste barrée) :

1. **auth.log** : quelqu'un a forcé le mot de passe SSH.
2. **access.log** : l'attaquant cherche à avoir le mot de passe et des infos.
3. **dns.log** : ~~on dirait une attaque SQL~~ → **corrigé après vérification : tunnel DNS / exfiltration** depuis 10.0.0.23 (L26-L65).

**Comparaison avec l'analyse du LLM** *(rédigée par Claude, assistant de code, à partir de mes constats)* :
- **1. Confirmé**, et le LLM va plus loin : les lignes 7 à 63 montrent l'attaque réussie sur le compte `deploy`, puis la création d'un compte `support` avec les droits sudo (L65-L67) et une modification de crontab (L68-L70). Ce qui se passe **après** la connexion n'était pas dans mon constat.
- **2. Confirmé** (injection SQL sur la table `users`, L53), mais le **webshell** `cmd.php` qui exécute des commandes sur le serveur (L56-L58), la partie la plus grave, n'y était pas.
- **3. Erreur** : ce n'est pas une injection SQL, c'est un **tunnel DNS / une exfiltration**. Le poste 10.0.0.23 envoie 40 requêtes avec des sous-domaines longs et aléatoires vers un seul domaine (L26-L65). Le LLM l'a identifié correctement.

**Bilan :** le LLM a été plus complet que cette première lecture rapide (webshell vu, tunnel DNS bien identifié). Comme chaque affirmation cite sa ligne de log, on a pu vérifier qu'il avait raison sur le point 3, plutôt que de le croire sur parole.

---

## Analyse détaillée de référence (rédigée par Claude, assistant de code)

## auth.log (72 lignes, serveur srv-web01)

| Lignes | Constat |
|---|---|
| L1-L6, L72 | Activité normale d'`alice` (clé publique ED25519, depuis 192.0.2.10), `sudo apt update`. Détail : la session ouverte en L2 par `sshd[1204]` est fermée en L6 par `sshd[1877]` (PID différent, incohérence mineure du log). |
| L7-L61 | **Attaque par mots de passe** depuis **203.0.113.45**, le 15/10 de 02:14:04 à 02:15:54 : **47** « Failed password » sur **12 comptes** en boucle (deploy ×5, admin, root, test, oracle, ubuntu, postgres, user, guest, git ×4, ftpuser, pi ×3), plus 9 « Connection closed … [preauth] ». Plusieurs comptes = *password spraying* / force brute. |
| L62-L64 | **Connexion réussie** : nouvel échec pour `deploy` (L62, 02:16:09) puis « **Accepted password for deploy from 203.0.113.45** » (L63, 02:16:12). Le compte `deploy` est compromis. Incohérence : L62 et L63 ont le même PID 2471 mais des ports différents (52110 / 52114). |
| L65-L66 | `deploy` utilise `sudo` pour **créer un compte `support`** (UID 1004, shell bash). |
| L67 | `deploy` ajoute `support` au **groupe sudo** : porte dérobée avec droits root. |
| L68-L70 | `deploy` **modifie sa crontab** (02:18:30-02:18:41) : persistance probable. Le contenu de la tâche n'est **pas** dans les logs. |
| L71 | Fin de session de `deploy` à 02:21:07 (durée environ 5 minutes). |

Non visible : aucune ligne « Invalid user » (habituelle avec OpenSSH), ce qu'a fait `support` ensuite, le contenu de la crontab. L'authentification par mot de passe est activée pour `deploy`.

## access.log (64 lignes, serveur web)

| Lignes | Constat |
|---|---|
| L1-L30, L59-L64 | Navigation normale (192.0.2.10, .23, .88), Firefox, codes 200. |
| L31-L50 | **Énumération de répertoires** par **198.51.100.77** avec `gobuster/3.6`, 14:03:00-14:03:10 (20 requêtes en 10 s). Réponses intéressantes : `/backup.sql` **200** (5840 octets : fuite de sauvegarde probable), `/.git/config` **403** (existe mais protégé), `/uploads/` **200** (listage du dossier ?), `/admin/login.php` 200, `/robots.txt` 200, `/admin` 301. |
| L51-L55 | **Injection SQL** avec `sqlmap/1.7.2` sur `products.php?id=` : apostrophe → **500** (erreur SQL), `OR '1'='1` → 500, **`UNION SELECT 1,username,password FROM users` → 200**, `information_schema.tables` → 200, `SLEEP(5)` → 500. Les 200 sur les UNION laissent penser que l'extraction a marché (non prouvé : on n'a pas le contenu des réponses). |
| L56 | `POST /uploads/` → 200 depuis la même IP, avec un User-Agent **Firefox** (changement d'outil, ou usurpation). Dépôt de fichier probable. |
| L57-L58 | **Webshell** : `/uploads/cmd.php?c=id` puis `?c=cat /etc/passwd`, réponses 200 (54 et 1840 octets) → exécution de commandes sur le serveur. |

Chronologie : reconnaissance (14:03) → SQLi (14:04) → dépôt (14:05:59) → exécution (14:06). Même IP que les alertes A-003 et A-004 du job 07.

## dns.log (73 lignes)

| Lignes | Constat |
|---|---|
| L1-L25, L66-L73 | Requêtes normales de 10.0.0.12, .15, .23 vers des domaines connus, type A. |
| L26-L65 | **40 requêtes** de **10.0.0.23** en **81 s** (15:30:03-15:31:24) vers des sous-domaines aléatoires de **`t.exfil-demo.example.invalid`** : étiquettes de **48 à 58 caractères**, alphabet **base32** (a-z, 2-7), **entropie moyenne 4,49 bits/caractère** (contre 1,6 à 2,5 pour un nom normal), 30 A + 10 TXT. Environ 2,1 Ko encodés. Signature d'un **tunnel DNS / exfiltration**. |

Non visible : les réponses DNS, ce qui a été envoyé (décodage base32 direct : données binaires, sans doute chiffrées), le processus à l'origine sur 10.0.0.23.

## Trois incidents, a priori indépendants

1. Compromission SSH de `deploy` sur srv-web01 (nuit, 02:14).
2. Attaque web (SQLi + webshell) depuis 198.51.100.77 (14:03).
3. Exfiltration DNS depuis le poste interne 10.0.0.23 (15:30).

Aucune ligne ne relie les trois (IP différentes). Lien possible mais **non prouvé** : 10.0.0.23 pourrait être une machine touchée par l'un des deux premiers.
