# Revue de sécurité de `boutique_app_corrige.py`

Analyse statique uniquement : rien n'a été exécuté. Aucune faille critique ne reste. Les principales failles initiales (désérialisation, injection SQL, injection de commande, XSS, traversal) sont bien fermées. Il reste des failles d'authentification, de contrôle d'accès et de robustesse.

| # | Ligne(s) | Faille | CWE | Gravité | Exploitation possible | Correctif (Python minimal) |
|---|---|---|---|---|---|---|
| 1 | 35-45 | Aucune limitation des essais de connexion (correctif [11] non appliqué) | CWE-307 Improper Restriction of Excessive Authentication Attempts | élevée | Un attaquant peut tester automatiquement de nombreux mots de passe sur un compte (par ex. admin) sans être bloqué. | `from flask_limiter import Limiter`<br>`from flask_limiter.util import get_remote_address`<br>`limiter = Limiter(get_remote_address, app=app)`<br>puis `@limiter.limit("5 per minute")` sous `@app.route` de `login` |
| 2 | 73-78 | `/ping` accessible sans authentification | CWE-306 Missing Authentication for Critical Function | moyenne | Tout visiteur anonyme peut faire lancer des `ping` par le serveur vers n'importe quelle IP valide, y compris loopback et réseau interne, et déduire quelles machines répondent. | `if session.get("role") != "admin": abort(403)` en début de `ping()` (filtrage des IP internes : voir #5) |
| 3 | 59-62 | `/download` sans contrôle d'accès, et fichier servi en inline | CWE-862 Missing Authorization | moyenne | Quiconque connaît ou devine un nom de fichier de `uploads/` peut le télécharger sans se connecter. | `if "user_id" not in session: abort(401)`<br>`return send_from_directory(UPLOAD_DIR, filename, as_attachment=True)` |
| 4 | 77 | `subprocess.check_output` sans timeout, erreurs non gérées | CWE-400 Uncontrolled Resource Consumption | moyenne | Des requêtes répétées vers des IP qui ne répondent pas immobilisent les workers (déni de service), et un échec de `ping` donne une erreur 500. | `try: output = subprocess.check_output(["ping","-c","1","-W","2",host], timeout=5)`<br>`except subprocess.SubprocessError: abort(504)` |
| 5 | 76-78 | Validation d'IP incomplète : `ValueError` non gérée (erreur 500), identifiant de portée IPv6 (`%…`) accepté sur Python ≥ 3.9 (comportement de la stdlib, non testé ici), IP internes acceptées, sortie renvoyée en `text/html` par défaut | CWE-20 Improper Input Validation | faible | Une valeur de type `adresse%suffixe` passe la validation et est transmise à `ping`. L'injection de commande reste exclue (pas de shell), mais l'effet réel n'est pas testé. | `if "%" in host: abort(400)`<br>`try: ip = ipaddress.ip_address(host)`<br>`except ValueError: abort(400)`<br>`if not ip.is_global: abort(400)`<br>`return output, 200, {"Content-Type": "text/plain"}` |
| 6 | 43, 83 | Le rôle admin est lu dans le cookie de session et jamais revérifié en base | CWE-613 Insufficient Session Expiration | faible | Un administrateur déchu, ou un cookie volé, garde l'accès à `/admin/users` jusqu'à l'expiration du cookie. | Dans `list_users`, lire `SELECT role FROM users WHERE id = ?` avec `session.get("user_id")` et faire `abort(403)` si le rôle n'est pas `admin` |
| 7 | 24-25, 43 | Cookie de session sans attributs `Secure` ni `SameSite` configurés | CWE-614 Sensitive Cookie in HTTPS Session Without 'Secure' Attribute | faible | Si l'appli est servie en HTTPS derrière un proxy, le cookie (qui contient le rôle) peut transiter en clair lors d'une requête HTTP interceptée. | `app.config.update(SESSION_COOKIE_SECURE=True, SESSION_COOKIE_SAMESITE="Lax")` |
| 8 | 40-41 | Écart de temps de réponse : aucun hachage n'est calculé si l'utilisateur n'existe pas | CWE-208 Observable Timing Discrepancy | faible | La réponse est plus rapide pour un nom inconnu que pour un nom existant, ce qui permet de dresser la liste des comptes valides. | `DUMMY = generate_password_hash("x")` (import à ajouter), puis `ok = check_password_hash(row[2] if row else DUMMY, password)` et `if row and ok:` |
| 9 | 67 | Base64 ou JSON invalide, ou UTF-8 invalide : exceptions non gérées (erreur 500) ; aucune limite de taille visible | CWE-755 Improper Handling of Exceptional Conditions | faible | Un POST mal formé provoque une erreur 500 systématique, et un corps volumineux est accepté. | `try: state = json.loads(base64.b64decode(request.form["state"], validate=True))`<br>`except ValueError: abort(400)`<br>et `app.config["MAX_CONTENT_LENGTH"] = 1_000_000` |

## Évaluation des correctifs déjà appliqués

- **[1] pickle → JSON (l. 67)** : suffisant contre l'exécution de code, car `json.loads` n'exécute rien. Il reste la gestion d'erreurs (#9). Si `state` alimente un jour la session ou le rôle, il faudra le valider, ce que le code ne montre pas.
- **[2] ping (l. 76-77)** : suffisant contre l'injection de commande (liste d'arguments, pas de shell, et une IP ne peut pas commencer par `-`). Insuffisant pour le reste de l'endpoint (#2, #4, #5).
- **[3][4] SQL (l. 40, 52)** : suffisant, les paramètres sont liés. Les jokers `%` et `_` de LIKE ne sont pas échappés, mais cela élargit seulement les résultats.
- **[5] debug désactivé, 127.0.0.1 (l. 91)** : suffisant contre le débogueur Werkzeug. `app.run` reste un serveur de développement.
- **[6] send_from_directory (l. 62)** : suffisant contre le path traversal. Insuffisant côté droits d'accès (#3).
- **[7] contrôle admin (l. 83)** : suffisant pour bloquer les non-admins. `login()` remplit bien la session (l. 42-43, avec `session.clear()` avant). La réserve est le rôle non revérifié (#6).
- **[8] SECRET_KEY dans l'environnement (l. 25)** : suffisant sur le principe, car l'appli plante au démarrage si la variable manque. La force de la valeur n'est pas vérifiable.
- **[9] check_password_hash (l. 41)** : suffisant si la base contient bien des empreintes Werkzeug. Reste l'écart de temps (#8).
- **[10] escape (l. 53, 55)** : suffisant, car toutes les valeurs sont insérées en contenu de balise, pas en attribut ni en JavaScript.
- **[11] limitation des essais** : non appliqué, la faille #1 est donc toujours présente.
- **[12] `closing` (l. 39, 51, 85)** : suffisant, les connexions sont fermées. Il n'y a aucune écriture, donc pas de besoin de commit.

## Non vérifié

- Le contenu de `init_db_corrige.py` et de `boutique.db`, la valeur de `SECRET_KEY`, et le contenu de `uploads/` (liens symboliques, fichiers HTML ou SVG) ne sont pas dans le code fourni.
- Le déploiement (proxy, HTTPS) et les versions de Python, Werkzeug et `ping` ne sont pas connus, et le comportement du point #5 n'a pas été testé.
- Aucune exécution ni test dynamique : seules les lignes visibles ont été analysées.