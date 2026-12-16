# Rapport d'incident n°2 – Injection SQL et webshell sur le serveur web

**Source :** `annexes/logs/access.log` (fictif) · **Date des faits :** 15/10, 14:03-14:06 · **Gravité :** **critique** (exécution de commandes sur le serveur)
Rédigé à partir de l'analyse du LLM, **chaque élément revérifié dans le log**.

## Résumé
L'IP **198.51.100.77** a scanné le site (gobuster), trouvé **/backup.sql** (200) et **/uploads/** (200), exploité une **injection SQL** sur `products.php?id=` (sqlmap, UNION SELECT sur `users` en 200), déposé un fichier dans `/uploads/`, puis exécuté des commandes via **`/uploads/cmd.php`**.

## Chronologie
| Heure | Lignes | Événement |
|---|---|---|
| 14:03:00-14:03:10 | L31-L50 | Énumération gobuster (20 requêtes en 10 s) ; 200 sur `/backup.sql`, `/uploads/`, `/admin/login.php`, `/robots.txt` |
| 14:03:57-14:04:24 | L51-L55 | sqlmap : erreurs 500 puis **UNION SELECT username,password FROM users → 200** (L53) |
| 14:05:59 | L56 | `POST /uploads/` → 200 (User-Agent Firefox : passage en manuel) |
| 14:06:11-14:06:31 | L57-L58 | `cmd.php?c=id`, `cmd.php?c=cat /etc/passwd` → 200 |

## IoC vérifiés
| Type | Valeur | Lignes |
|---|---|---|
| IP | 198.51.100.77 | L31-L58 |
| User-Agent | gobuster/3.6 ; sqlmap/1.7.2#stable | L31-L50 ; L51-L55 |
| Webshell | /uploads/cmd.php (paramètre `c`) | L57-L58 |
| Fichier exposé | /backup.sql (5840 o) | L39 |

**ATT&CK** (vérifiés) : T1595.003 Wordlist Scanning, T1190 Exploit Public-Facing Application, T1505.003 Web Shell, T1059.004 Unix Shell, T1087.001 Local Account (lecture de /etc/passwd).

**Non prouvé** : que `cmd.php` vienne du POST L56, que l'extraction SQL ait réussi (corps des réponses non journalisé), le contenu de `backup.sql`.

## Recommandations
1. **Immédiat** : isoler le serveur, supprimer `/uploads/cmd.php` après copie pour analyse, bloquer 198.51.100.77, retirer `/backup.sql` du web.
2. **Considérer les comptes `users` comme volés** : réinitialiser les mots de passe.
3. **Corriger** : requêtes préparées dans `products.php` ; interdire l'exécution PHP dans `/uploads/` ; désactiver le listage des dossiers ; vérifier l'upload (type, extension, renommage).
4. **Détecter** : règles Sigma testées (`regles_llm/`) : outils par User-Agent (L31-L55) et script PHP appelé dans `/uploads/` (L57-L58).
