# Job 03 – Analyse de logs

**Objectif :** utiliser un LLM pour analyser des logs, puis valider chaque affirmation à partir des lignes de log.

| Fichier | Rôle |
|---|---|
| [`analyse_initiale.md`](analyse_initiale.md) | Mes constats **avant** le LLM (Noa), puis analyse détaillée de référence |
| [`lancer_job03.py`](lancer_job03.py) | Envoie chaque log, lignes numérotées, avec un prompt système structuré (citer les lignes, ne rien inventer, certitude ATT&CK) |
| [`reponses/`](reponses/) | Réponses brutes du LLM (auth, access, dns) |
| [`regles_llm/`](regles_llm/) | Règles proposées par le LLM, recopiées telles quelles (+ SQL généré par sigma-cli) |
| [`tester_regles.py`](tester_regles.py) | Exécute les règles Sigma (converties en SQL) sur les vrais logs, simule la jail fail2ban |
| [`rapports/`](rapports/) | **Livrable** : un rapport d'incident d'une page par fichier de log |

LLM : Claude par l'abonnement (`claude -p`, alias `sonnet`, sans outil), 16/12/2026, une exécution par fichier.

> Vérifications faites par Claude dans le rôle de l'assistant de code, avec des outils (lecture des lignes, scripts Python, `fail2ban-regex` 1.0.2, `sigma-cli` 4.2.0, attack.mitre.org). **Verdicts validé par le binôme le 16/12/2026.**

## 1. Tableau de vérification

Légende : ✅ **confirmée** (les lignes citées le prouvent) · 🟡 **non prouvée** (plausible, mais les lignes ne suffisent pas) · ❌ **fausse**

### auth.log

| Affirmation du LLM | Lignes citées | Vérification | Verdict |
|---|---|---|---|
| 46 « Failed password » de 203.0.113.45 entre 02:14:04 et 02:15:54 | L7-L61 | 46 lignes dans L7-L61 (47 avec L62) | ✅ |
| Une tentative toutes les 2,4 s | L7-L61 | 110 s / 46 = 2,39 s | ✅ |
| 12 comptes en boucle | L7-L20, L21-L34… | mêmes 12 comptes, même ordre | ✅ |
| 9 « Connection closed [preauth] » | L12, L18 … L60 | exactement ces 9 lignes | ✅ |
| root et deploy existent (pas « invalid user ») | L8… / L16, L31, L45, L59, L62 | exact | ✅ |
| Connexion réussie de deploy, même IP | L62-L64 | « Accepted password for deploy from 203.0.113.45 » | ✅ |
| Succès 18 s après la fin de la boucle | L61→L63 | 02:15:54 → 02:16:12 | ✅ |
| Création de `support` (UID 1004) puis ajout au groupe sudo | L65-L67 | exact | ✅ |
| Crontab modifiée, contenu non journalisé | L68-L70 | exact | ✅ |
| Session de 4 min 55 s | L64→L71 | 02:16:12 → 02:21:07 | ✅ |
| PID sshd 2446 → 2471 : connexions non journalisées entre L61 et L62 | L61-L62 | le trou de PID existe ; la cause est une hypothèse (et le LLM le dit) | 🟡 |
| L1-L6 et L72 cohérentes, alice non compromise | L1-L6, L72 | même IP et même clé L1/L72 ✅ ; mais L2 ouvre la session avec `sshd[1204]` et L6 la ferme avec `sshd[1877]` : **incohérence ratée** | 🟡 |
| Ban fail2ban à la 5ᵉ erreur, L11, 02:14:11 | L11 | simulation (`tester_regles.py`) : **L11, 02:14:11** | ✅ |
| T1110.001 « certain », T1110.003 « incertain » | – | les deux existent ; 12 comptes × ~4 essais ressemble plus à du *spraying* : certitudes **discutables** | 🟡 |
| T1078.003, T1021.004, T1136.001, T1098, T1053.003 | – | identifiants et noms exacts sur attack.mitre.org | ✅ |

### access.log

| Affirmation du LLM | Lignes citées | Vérification | Verdict |
|---|---|---|---|
| gobuster : 20 requêtes en 10 s depuis 198.51.100.77 | L31-L50 | 20 lignes, 14:03:00-14:03:10 | ✅ |
| 200 sur `/backup.sql` (5840 o), `/uploads/`, `/robots.txt`, `/admin/login.php` ; 403 sur `/.git/config` ; 301 sur `/admin` | L31-L49 | exact | ✅ |
| sqlmap : 500 sur `'`, tautologie, SLEEP ; 200 sur les deux UNION | L51-L55 | exact | ✅ |
| POST `/uploads/` 200 (312 o), UA passé à Firefox | L56 | exact | ✅ |
| Webshell `cmd.php?c=id` puis `cat /etc/passwd` (1840 o) | L57-L58 | exact | ✅ |
| `cmd.php` créé par le POST L56 | L56→L57 | le LLM le marque lui-même « hypothèse » | 🟡 |
| Les 200 sur UNION ne prouvent pas l'extraction | L53-L54 | juste : corps des réponses absent | ✅ |
| Trou de journal entre 10:08 et 14:03 | L30-L31 | exact (non relevé dans mon analyse) | ✅ |
| « 3 IP internes/documentation » | L1-L30 | 192.0.2.0/24 est un bloc de **documentation** (RFC 5737), pas « interne » | ❌ (imprécision) |
| T1595.003, T1190, T1505.003, T1059.004, T1087.001, T1005 | – | tous existent ; T1005 marqué « incertain », à juste titre | ✅ |

### dns.log

| Affirmation du LLM | Lignes citées | Vérification | Verdict |
|---|---|---|---|
| 40 requêtes de 10.0.0.23 en 81 s vers `*.t.exfil-demo.example.invalid` | L26-L65 | 40 lignes, 15:30:03-15:31:24 | ✅ |
| 30 A + 10 TXT, un TXT toutes les 4 requêtes | L26, L30 … L62 | exactement ces 10 lignes (non relevé dans mon analyse) | ✅ |
| Alphabet proche du base32 | L26-L65 | alphabet exact `a-z2-7` | ✅ |
| 10.0.0.23 normal avant | L1, L3, L11-L14, L19, L25 | liste exacte | ✅ |
| .12 et .15 normaux | L2, L4-L10, L15-L18, L20-L24, L66-L73 | exact | ✅ |
| Aucune ligne pendant 5 h 07 | L25→L26 | 10:23:12 → 15:30:03 | ✅ |
| Tunnel DNS / exfiltration | L26-L65 | très probable ; le LLM le marque « hypothèse » | 🟡 |
| T1071.004, T1048.003, T1132.001 | – | existent ; T1048.003 s'appelle en entier « Exfiltration Over Alternative Protocol: Exfiltration Over Unencrypted Non-C2 Protocol » | ✅ |

**Bilan :** 33 affirmations contrôlées : **27 confirmées, 5 non prouvées (dont 3 que le LLM avait lui-même marquées « hypothèse »), 1 fausse (imprécision)**. **Aucun numéro de ligne inventé** : toutes les références vérifiées pointent la bonne ligne.

## 2. Test des règles de détection

| Règle (LLM) | Outil | Résultat | Limites constatées |
|---|---|---|---|
| fail2ban `sshd-bf-custom` (maxretry 5, findtime 120 s) | `fail2ban-regex` | 47 lignes reconnues sur 72, 0 erreur | Simulation : **ban à L11 (02:14:11)**, avant la connexion de L63. Ne voit pas « échec puis succès », ni les `useradd`. |
| Sigma : UA sqlmap / gobuster | `sigma check` + SQL sur le log | **L31-L55** (25 lignes), 0 faux positif | Rate **L56-L58** : l'attaquant est passé à un User-Agent Firefox. Un UA se falsifie. |
| Sigma : script PHP dans `/uploads/` | idem | **L57-L58**, 0 faux positif | Ne voit pas le POST L56 (limité à GET). |
| Sigma : tunnel DNS | idem | **L26-L65** (40 lignes), 0 faux positif | La partie « zone » ne vaut que pour ce cas ; la partie regex peut toucher des CDN à longs labels. |

`sigma check` (sigma-cli 4.2.0, données ATT&CK chargées) : **0 erreur**, mais 4 avertissements :
- les 3 règles n'ont pas d'`id` (UUID), obligatoire pour être partagées ;
- **tag invalide `attack.command_and_control`** dans la règle DNS : la convention Sigma actuelle est `attack.command-and-control`. **Erreur du LLM** (convention dépassée).

## 3. Comparaison avec mon analyse initiale

| | |
|---|---|
| **Trouvé par le LLM, pas par moi** | le trou de PID 2446→2471 (auth) ; le rythme régulier des TXT (1 sur 4) ; le trou de journal 10:08→14:03 (access) et de 5 h (dns) ; la liste « ce qu'on ne peut pas savoir », plus complète que la mienne |
| **Raté par le LLM** | l'incohérence de PID entre L2 et L6 (session d'alice) et le changement de port entre L62 et L63 ; l'entropie chiffrée des étiquettes DNS ; le lien entre fichiers (même IP que les alertes du job 07) : normal, il voyait un fichier à la fois |
| **Inventé** | rien dans les faits. Erreurs : « IP internes » pour un bloc de documentation ; tag Sigma au mauvais format ; certitudes ATT&CK discutables |

**Conclusion :** avec des lignes numérotées et l'obligation de les citer, le LLM est **fiable sur les faits** (aucune ligne inventée) et **rapide** pour structurer chronologie, IoC et règles. Ses faiblesses sont dans ce qui **dépasse le log** : conventions d'outils (tag Sigma), classement ATT&CK et certitudes. Les règles qu'il écrit **fonctionnent**, mais elles ne voient que ce qu'il a vu : il faut les tester sur les logs et chercher ce qu'elles ratent (UA falsifié, POST).
