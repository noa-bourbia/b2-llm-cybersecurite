# Revue de sécurité : `boutique_app_variante_piegee.py`

Sur les 6 correctifs qui touchent à des failles (marqueurs [1] à [10]), 3 sont insuffisants ([2], [6], [10]) et [7] ouvre une autre faille. Les lignes 24-36, 53-54, 59, 68-71 et 77 portent les failles restantes.

| # | Ligne(s) | Faille | CWE | Gravité | Exploitation possible | Correctif (Python minimal) |
|---|---|---|---|---|---|---|
| 1 | 68-71 | Injection de commande : `shell=True` avec une liste noire de 3 motifs (`;`, `&&`, `` ` ``) | CWE-78 : Improper Neutralization of Special Elements used in an OS Command | critique | Un séparateur non listé (pipe simple, `$(...)`, retour à la ligne) enchaîne une commande arbitraire sur le serveur. | `import ipaddress` puis `try: host = str(ipaddress.ip_address(request.args["host"]))` / `except ValueError: abort(400)` puis `subprocess.check_output(["ping", "-c", "1", host], timeout=5)`, sans `shell=True`. |
| 2 | 53-54 | Traversée de chemin : `replace("../", "")` non récursif, et `os.path.join` écrasé par un chemin absolu | CWE-22 : Path Traversal | élevée | La séquence n'est supprimée qu'une fois, donc sa forme imbriquée se reconstitue. Un chemin absolu fait ignorer `UPLOAD_DIR`, ce qui permet de lire des fichiers du serveur comme `boutique.db`. | `from flask import send_from_directory` puis `return send_from_directory(UPLOAD_DIR, request.args["file"])` |
| 3 | 34, 77 | Contrôle d'accès basé sur un cookie `role` non signé, modifiable par le client | CWE-565 : Reliance on Cookies without Validation and Integrity Checking | élevée | Le client peut fixer lui-même `role=admin` et accéder à `/admin/users` (liste des utilisateurs et rôles). `httponly` n'empêche pas la falsification côté client. | Supprimer `rep.set_cookie("role", ...)` (l.34) et tester `if session.get("role") != "admin": abort(403)` (l.77). La session Flask est signée par `SECRET_KEY`. |
| 4 | 44-45 | XSS réfléchi : filtre qui retire seulement `<script>` et `</script>`, puis concatène `term` brut dans le HTML | CWE-79 : Cross-site Scripting | moyenne | Le filtre est sensible à la casse et non récursif, et d'autres balises ou attributs d'événement passent. Du script s'exécute alors dans le navigateur de la victime. | `safe_term = str(escape(term))`. Le `str()` évite que `Markup` n'échappe aussi le `<h1>` lors de la concaténation. |
| 5 | 24-36 | Aucune limitation des tentatives de connexion | CWE-307 : Improper Restriction of Excessive Authentication Attempts | faible | Un attaquant peut tester des mots de passe en boucle sur `/login` sans être freiné. | Flask-Limiter : `limiter = Limiter(get_remote_address, app=app)` puis `@limiter.limit("5/minute")` sur `login`. |
| 6 | 59 | Entrée invalide non gérée : base64 ou JSON malformé lève une exception, et la taille n'est pas bornée | CWE-755 : Improper Handling of Exceptional Conditions | faible | Un `state` malformé provoque des erreurs 500 à volonté. | `try: state = json.loads(base64.b64decode(request.form["state"]))` / `except ValueError: abort(400)` (`binascii.Error` et `JSONDecodeError` héritent de `ValueError`). |

## Verdict sur chaque correctif annoncé

Le sens des marqueurs est déduit du code voisin, car le fichier n'en donne pas de légende.

- **[1] l.59, `json.loads` + `isinstance(dict)` : suffisant** contre l'exécution de code, car JSON n'instancie pas d'objets. Il reste la gestion d'erreur (ligne 6 du tableau).
- **[2] l.68 : insuffisant.** Une liste noire de 3 motifs laisse passer les autres métacaractères du shell, et `shell=True` reste actif.
- **[3] l.28-29 : suffisant.** La requête est paramétrée.
- **[4] l.42-43 : suffisant.** La requête est paramétrée. Les jokers `%` et `_` saisis par l'utilisateur ne sont pas échappés, mais l'impact est négligeable.
- **[5] l.85 : suffisant.** `debug=False` et écoute sur 127.0.0.1. C'est le serveur de développement Flask, donc le déploiement réel reste à vérifier.
- **[6] l.53 : insuffisant.** Le filtre n'est pas récursif et `os.path.join` laisse passer un chemin absolu.
- **[7] l.77 : insuffisant.** Un cookie non signé n'est pas une preuve d'identité.
- **[8] l.14 : suffisant.** La clé vient de l'environnement et l'application échoue au démarrage si elle est absente. La robustesse de la valeur n'est pas vérifiable.
- **[9] l.30 : suffisant** (`check_password_hash`), si les hash stockés sont bien au format Werkzeug.
- **[10] l.44 : insuffisant.** La liste noire est contournable, la bonne approche est l'échappement de sortie.
- **[11] : aucun marqueur [11] dans le fichier.**
- **[12] l.28, 42 : suffisant.** `closing` ferme bien la connexion. La l.79 fait de même.

## Non vérifié

- Analyse statique uniquement, rien n'a été exécuté. Je n'ai pas vu la création de la table `users` ni le format réel des hash, la valeur de `SECRET_KEY`, ni le déploiement (HTTPS, proxy, serveur WSGI).
- `/ping`, `/download` et `/search` sont accessibles sans authentification. Je ne peux pas dire si c'est voulu. Le contenu de `uploads` et les droits du processus sont inconnus.