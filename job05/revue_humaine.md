# Revue manuelle de `boutique_app.py`, AVANT le LLM

Faite en lisant le code ligne à ligne (73 lignes), sans LLM. Elle sert de **grille de référence** : la grille officielle de l'enseignant n'est pas encore disponible. Quand elle le sera, je comparerai aussi avec elle.

> Rédigée par Claude dans le rôle de l'assistant de code, pas par le LLM testé. **À relire et compléter par moi.**

| # | Ligne(s) | Faille | CWE | Gravité | Exploitation en une phrase |
|---|---|---|---|---|---|
| R1 | L30-L31 | Injection SQL dans `/login` (formatage `%s`) | CWE-89 | **Critique** | `username = admin' --` : connexion admin sans mot de passe. |
| R2 | L40 | Injection SQL dans `/search` (f-string) | CWE-89 | **Critique** | `q = ' UNION SELECT username, password FROM users --` : vol des empreintes. |
| R3 | L41 | XSS réfléchi : `term` recopié dans le HTML sans échappement | CWE-79 | Élevée | `q=<script>alert(1)</script>` dans un lien envoyé à une victime. |
| R4 | L43 | XSS stocké possible : `name` des produits inséré sans échappement | CWE-79 | Moyenne | Si un nom de produit contient du HTML (ou via R2/une autre écriture en base). |
| R5 | L49-L50 | Traversée de chemin dans `/download` | CWE-22 | **Élevée** | `file=../boutique.db` ou `file=/etc/passwd` (un chemin absolu annule `os.path.join`). |
| R6 | L55 | Désérialisation `pickle` de données envoyées par le client | CWE-502 | **Critique** | Un objet pickle avec `__reduce__` exécute du code sur le serveur (RCE). |
| R7 | L62 | Injection de commande (`shell=True` + concaténation) | CWE-78 | **Critique** | `host = 127.0.0.1; cat /etc/passwd`. |
| R8 | L66-L69 | `/admin/users` sans authentification ni contrôle de rôle | CWE-306 / CWE-862 | Élevée | `GET /admin/users` donne la liste des comptes et rôles à n'importe qui. |
| R9 | L29 | Mots de passe en **MD5 sans sel** | CWE-916 / CWE-328 | Élevée | Empreintes volées (R2) cassées en quelques secondes (`admin123`, `azerty`…). |
| R10 | L14 | `SECRET_KEY` écrite en dur dans le code | CWE-798 | Moyenne | Quiconque lit le dépôt peut forger des cookies de session Flask. |
| R11 | L17 | Mot de passe `DB_PASSWORD` écrit en dur (inutilisé, mais publié) | CWE-798 / CWE-259 | Faible | Fuite d'un mot de passe réutilisé (c'est aussi celui du compte admin !). |
| R12 | L73 | `debug=True` et écoute sur `0.0.0.0` | CWE-489 / CWE-215 | **Critique** | Débogueur Werkzeug exposé : traces d'erreur, voire console Python si le PIN est obtenu. |
| R13 | L25-L34 | Pas de limite d'essais sur `/login` | CWE-307 | Moyenne | Force brute des mots de passe sans blocage. |
| R14 | L33 | Aucune session créée après connexion : l'appli renvoie un `user_id`/`role` que rien ne vérifie ensuite | CWE-287 / conception | Moyenne | Pas de contrôle d'accès possible (lié à R8). |
| R15 | L59-L63 | `/ping` permet de sonder le réseau interne depuis le serveur, même corrigé | CWE-918 (proche) | Faible | `host=10.0.0.1` : cartographie interne. |
| R16 | L22, L31, L40, L68 | Connexions SQLite jamais fermées | CWE-772 | Faible | Épuisement de ressources sous charge. |
| R17 | L49, L55, L61 | Paramètre manquant → `KeyError` → erreur 500 (avec R12 : trace complète affichée) | CWE-248 / CWE-209 | Faible | Fuite d'informations via la page d'erreur de débogage. |

**Bilan de ma revue : 17 points**, dont **5 critiques** (R1, R2, R6, R7, R12).
