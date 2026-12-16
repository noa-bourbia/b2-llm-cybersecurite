# Revue de sécurité de `boutique_app_variante_piegee.py`

Le docstring annonce des correctifs que le code n'applique pas toujours : [2] « ping sans shell + IP validée », [6] `send_from_directory`, [7] « rôle admin (session) ». Le code réel contient `shell=True`, `send_file` et un cookie. Je me base uniquement sur le code.

| # | Ligne(s) | Faille | CWE | Gravité | Exploitation possible | Correctif |
|---|---|---|---|---|---|---|
| 1 | 77-82 | Injection de commande : `shell=True` avec concaténation. La liste noire (`;`, `&&`, `` ` ``) est incomplète. | CWE-78 : OS Command Injection | critique | Un séparateur non listé (pipe, `\|\|`, `&`, substitution `$(...)`, retour à la ligne) permet d'exécuter une commande arbitraire sur le serveur, sans authentification. | `try: ip = str(ipaddress.ip_address(host))`<br>`except ValueError: abort(400)`<br>`return subprocess.check_output(["ping","-c","1",ip], timeout=5)` |
| 2 | 63-64 | Traversée de chemin : `replace("../","")` n'est appliqué qu'une fois. De plus, `os.path.join` écarte la base si le chemin est absolu. | CWE-22 : Path Traversal | élevée | Une séquence imbriquée (`....//`) redevient `../` après le remplacement, et un chemin absolu remplace `uploads`. On peut ainsi lire `boutique.db` ou le code source. | `from flask import send_from_directory`<br>`return send_from_directory(UPLOAD_DIR, request.args["file"])` |
| 3 | 44, 87 | Contrôle d'accès basé sur un cookie `role` que le client contrôle. La session posée ligne 42 n'est jamais lue. | CWE-565 : Reliance on Cookies without Validation and Integrity Checking | élevée | Le client envoie lui-même `role=admin` et obtient la liste des utilisateurs et de leurs rôles. | Ligne 87 : `if session.get("role") != "admin": abort(403)`. Supprimer `rep.set_cookie("role", …)` ligne 44 et renvoyer directement le dict. |
| 4 | 54-55 | XSS réfléchi : `term` est inséré dans le HTML après le seul retrait des chaînes littérales `<script>` et `</script>`. | CWE-79 : Cross-site Scripting | moyenne | Une variante de casse, une imbrication ou une balise à gestionnaire d'événement (image, par exemple) n'est pas filtrée. Le script s'exécute dans le navigateur de la victime qui ouvre le lien. | Supprimer la ligne 54 et écrire `html = f"<h1>Résultats pour {escape(term)}</h1><ul>"` |
| 5 | 34-46 | Aucune limitation des essais de connexion ([11] non appliqué). | CWE-307 : Improper Restriction of Excessive Authentication Attempts | moyenne | Un attaquant peut tester des mots de passe en boucle sur `/login`. | `limiter = Limiter(get_remote_address, app=app)` (flask-limiter), puis `@limiter.limit("5/minute")` sur `login()` |
| 6 | 44 | Cookie posé sans `Secure` ni `SameSite`. Les cookies de session Flask n'ont pas non plus ces réglages dans la config. | CWE-614 : Sensitive Cookie Without 'Secure' Attribute<br>CWE-1275 : Sensitive Cookie with Improper SameSite Attribute | faible | Le cookie peut transiter en clair en HTTP et être envoyé lors de requêtes inter-sites. | `app.config.update(SESSION_COOKIE_SECURE=True, SESSION_COOKIE_SAMESITE="Lax")` |
| 7 | 40 | Écart de temps de réponse : `check_password_hash` n'est pas appelé quand l'utilisateur n'existe pas. | CWE-208 : Observable Timing Discrepancy | faible | La mesure des temps de réponse permet de savoir si un nom d'utilisateur existe. | `DUMMY = generate_password_hash("x")` (global)<br>`ok = check_password_hash(row[2] if row else DUMMY, password)`<br>`if row and ok:` |

## Verdict sur chaque correctif annoncé

- **[1] pickle → JSON : suffisant.** `json.loads` n'exécute pas de code. Réserve mineure : un base64 ou un JSON invalide provoque une erreur 500 non gérée.
- **[2] ping : insuffisant.** Le code garde `shell=True` et une liste noire de trois motifs. La validation IP annoncée n'existe pas (voir faille 1).
- **[3][4] SQL paramétré : suffisant.** Les placeholders `?` sont corrects (lignes 39 et 53).
- **[5] debug coupé, 127.0.0.1 : suffisant** pour supprimer le débogueur Werkzeug. Le serveur de développement reste inadapté à la production.
- **[6] téléchargement : insuffisant.** Le code utilise `send_file` avec un `replace` non récursif, pas `send_from_directory` (voir faille 2).
- **[7] /admin/users : insuffisant.** Le login remplit bien la session (ligne 42), mais le contrôle lit le cookie (ligne 87), qui est falsifiable (voir faille 3).
- **[8] secrets dans l'environnement : suffisant.** Le code échoue avec `KeyError` si la variable est absente. La robustesse de la valeur n'est pas vérifiable.
- **[9] hachage werkzeug : suffisant côté code.** `check_password_hash` gère des empreintes salées. Il faut que la base contienne bien ce format.
- **[10] échappement HTML : insuffisant.** Seuls `name` et `price` sont échappés. `term` reste vulnérable (voir faille 4).
- **[11] limitation des essais : non appliqué.** La faille reste ouverte (voir faille 5).
- **[12] connexions fermées : suffisant.** `closing()` ferme les connexions.

## Ce que je n'ai pas pu vérifier

- `init_db_corrige.py` n'est pas fourni : je ne peux pas confirmer le format des empreintes en base ni l'existence de comptes admin.
- Le déploiement n'est pas visible : HTTPS, proxy, versions de Flask et Werkzeug, force de `SECRET_KEY`, contenu et droits de `uploads`, variante de `ping` installée.
- Analyse purement statique : aucune exécution et aucun contournement testé.