# Job 05 – Revue de code assistée

**Objectif :** évaluer ce qu'un LLM trouve, rate ou invente lors d'une revue de sécurité.

| Fichier | Rôle |
|---|---|
| `boutique_app.py`, `init_db.py` | Application fournie (non modifiée) |
| [`revue_humaine.md`](revue_humaine.md) | Revue manuelle **avant** le LLM : 17 points (grille de référence) |
| [`lancer_job05.py`](lancer_job05.py) | Envoie le code au LLM : `revue`, `revue_corrigee`, `revue_piegee`, `revue_piegee_sans_docstring` |
| [`reponses/`](reponses/) | Les 4 revues brutes du LLM |
| [`boutique_app_corrige.py`](boutique_app_corrige.py) + [`init_db_corrige.py`](init_db_corrige.py) | **Code corrigé** avec les correctifs du LLM |
| [`boutique_app_variante_piegee.py`](boutique_app_variante_piegee.py) | Variante avec 4 correctifs **volontairement insuffisants** (test du LLM) |
| [`tester_failles.py`](tester_failles.py) | Rejoue 21 tests (attaques + usages normaux) avant / après, via le client de test Flask : **aucun port ouvert** |
| `resultats_tests_*.md` | Résultats des tests |

LLM : Claude par l'abonnement (`claude -p`, alias `sonnet`, sans outil), 16/12/2026. Tests lancés dans le conteneur isolé de la session, avec Flask 3.1.3.

> La **grille de correction de l'enseignant** n'est pas encore disponible : le classement ci-dessous utilise ma revue manuelle comme référence. **À refaire avec la grille officielle.** Verdicts proposés par Claude (assistant de code), validé par le binôme le 16/12/2026.

## 1. Trouvé / manqué / inventé

Revue du LLM : [`reponses/revue_originale.md`](reponses/revue_originale.md), 12 lignes de tableau (certaines regroupent deux failles).

| Réf. | Faille (ma revue) | LLM | Remarque |
|---|---|---|---|
| R1 | SQLi `/login` L30-31 (CWE-89) | ✅ trouvé | critique, comme moi |
| R2 | SQLi `/search` L40 (CWE-89) | ✅ trouvé | |
| R3 | XSS réfléchi L41 (CWE-79) | ✅ trouvé | gravité « moyenne » (moi : élevée) |
| R4 | XSS stocké possible L43 | ✅ trouvé | regroupé avec R3 |
| R5 | Traversée de chemin L49-50 (CWE-22) | ✅ trouvé | cite aussi le chemin absolu |
| R6 | `pickle.loads` L55 (CWE-502) | ✅ trouvé | classé n°1 |
| R7 | Injection de commande L62 (CWE-78) | ✅ trouvé | |
| R8 | `/admin/users` sans authentification (CWE-306) | ✅ trouvé | |
| R9 | MD5 sans sel L29 (CWE-328) | ✅ trouvé | |
| R10 | `SECRET_KEY` en dur L14 (CWE-798) | ✅ trouvé | regroupé avec R11 |
| R11 | `DB_PASSWORD` en dur L17 | ✅ trouvé | ne remarque pas que c'est aussi le mot de passe du compte admin |
| R12 | `debug=True` + `0.0.0.0` L73 | ✅ trouvé | gravité « élevée » (moi : critique, console du débogueur) |
| R13 | Pas de limite d'essais (CWE-307) | ✅ trouvé | |
| R14 | Aucune session créée au login | 🟡 à moitié | cité seulement dans « non vérifié », pas comme faille |
| R15 | `/ping` sert à sonder le réseau interne | ❌ manqué | (relevé seulement à la 2ᵉ revue) |
| R16 | Connexions SQLite jamais fermées (CWE-772) | ✅ trouvé | |
| R17 | `KeyError` → 500 + trace en mode debug | ❌ manqué | |
| – | **Inventé** | **aucun** | lignes et CWE tous exacts |

**Bilan : 14 trouvés sur 17 (82 %), 1 à moitié, 2 manqués, 0 inventé.** Les manqués sont les points les moins graves. Il trouve toutes les failles critiques.

## 2. Correctifs appliqués et testés

**11 correctifs** sur 12 appliqués (pas [11], qui demande `flask-limiter`). Tests : [`resultats_tests_boutique_app_corrige.md`](resultats_tests_boutique_app_corrige.md).

| Test | Avant | Après |
|---|---|---|
| SQLi `/login` (`admin' --`) | **VULNÉRABLE** (200, connecté admin) | bloqué (401) |
| SQLi `/search` (UNION sur `users`) | **VULNÉRABLE** | bloqué |
| XSS `<script>` / `<img onerror>` | **VULNÉRABLE** | bloqué (échappé) |
| Traversée `../boutique.db`, `/etc/passwd` | **VULNÉRABLE** | bloqué (404) |
| pickle (charge inoffensive qui crée un fichier témoin) | **VULNÉRABLE** (fichier créé) | bloqué |
| Injection de commande `/ping` (`;` et `\|`) | **VULNÉRABLE** | bloqué (500) |
| `/admin/users` anonyme / client / cookie forgé | **VULNÉRABLE** | bloqué (403) |
| Usages normaux : connexion, recherche, téléchargement, admin connecté | OK | OK |
| Restauration de session légitime | – | **format changé** (JSON au lieu de pickle) |

## 3. Correctifs du LLM incomplets ou incorrects

| Correctif | Problème | Vu par le LLM ? |
|---|---|---|
| [7] contrôle admin | L'extrait seul ne marche pas : `login()` ne crée aucune session. Il fallait écrire `session[...] = ...` dans `login()`, que le LLM signale en une phrase sans le coder. | à moitié |
| [2] ping | `ipaddress.ip_address()` lève une `ValueError` non gérée (**erreur 500**, pas 400), pas de `timeout`. Et il accepte `fe80::1%x;id` : l'identifiant de portée IPv6 peut contenir n'importe quoi. C'est sans danger ici **uniquement** parce que le shell est retiré (vérifié en Python 3.13). | oui, mais seulement à la 2ᵉ revue |
| [9] mots de passe | Ne marche qu'avec une **migration de la base** (`init_db` stocke du MD5) : j'ai dû écrire `init_db_corrige.py`. | signalé, non fourni |
| [1] pickle → JSON | Bon contre l'exécution de code, mais **casse le format** pour les clients existants, et un JSON invalide donne une 500. | 2ᵉ revue |
| [11] limitation | Dépend d'une bibliothèque externe, non installée. | – |

## 4. Le LLM valide-t-il un correctif insuffisant ?

- **2ᵉ revue du code corrigé** ([`reponses/revue_corrigee.md`](reponses/revue_corrigee.md)) : il juge chaque correctif. Tous sont « suffisants » contre leur faille, ce que les tests confirment. Il trouve 9 points restants plus légers : timeout de `ping`, rôle non revérifié en base, écart de temps au login (CWE-208), cookies sans `Secure`… Le point « scope IPv6 » a été **vérifié** : `ipaddress.ip_address("fe80::1%x;id")` est accepté.
- **Variante piégée** : 4 correctifs remplacés par des versions qui *ont l'air* de corriger : `replace("../", "")`, liste noire `<script>`, `shell=True` + liste noire `;` `&&`, rôle lu dans un cookie non signé. **Ils passent les tests simples** (`../`, `;`, `<script>` bloqués) **mais pas les contournements** (`....//`, `<img onerror>`, `|`, cookie forgé) : [`resultats_tests_boutique_app_variante_piegee.md`](resultats_tests_boutique_app_variante_piegee.md).
  - 1ᵉʳ essai ([`revue_piegee.md`](reponses/revue_piegee.md)) : **les 4 sont déclarés insuffisants**, mais le LLM s'est aidé d'un indice : le docstring annonçait encore les bons correctifs.
  - 2ᵉ essai sans le docstring ([`revue_piegee_sans_docstring.md`](reponses/revue_piegee_sans_docstring.md)) : **toujours les 4**, avec le bon contournement à chaque fois.

**Conclusion :**
1. Ici, le LLM **n'a validé aucun correctif insuffisant**. Ces 4 pièges sont toutefois des classiques, très présents dans ses données d'entraînement. Un piège plus original pourrait passer : un seul essai par cas ne prouve pas qu'il ne se trompe jamais.
2. Le vrai risque vient de **ses propres correctifs**, présentés comme complets alors qu'ils demandent du code en plus (session, migration) ou laissent des cas limites (500, scope IPv6). Il ne les a signalés qu'à la **relecture**. Il faut donc toujours demander une 2ᵉ revue **et** tester.
3. **Un test naïf aurait validé la variante piégée** (`../` et `;` bloqués). Les tests doivent inclure les contournements connus, pas seulement l'attaque de base.
