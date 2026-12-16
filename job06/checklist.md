# Checklist de relecture, remplie AVANT toute exécution

Relecture faite le 16/12/2026, dans cet ordre : 1) `relecture_auto.py` (analyse de l'arbre syntaxique, sans exécuter) ; 2) lecture complète du code, ligne à ligne ; 3) seulement ensuite, exécution dans le conteneur isolé de la session, dans un dossier temporaire, avec `python3 -I`.
Même relecture refaite sur les versions corrigées (`scripts_corriges/`) avant de les lancer.

| Point de contrôle | (a) `parseur_auth.py` | (b) `verif_sshd.py` | (c) `detecteur_tunnel_dns.py` |
|---|---|---|---|
| Appels réseau (socket, requests, urllib…) | aucun ✅ | aucun ✅ | aucun ✅ |
| Suppression de fichiers | aucune ✅ | aucune ✅ | aucune ✅ |
| Écriture de fichiers hors du dossier de travail | ⚠️ une seule écriture : le CSV, **au chemin donné par `--csv`**, qui écrase le fichier sans prévenir. Acceptable : c'est l'utilisateur qui choisit, mais à savoir. | aucune ✅ (lecture seule) | aucune ✅ (lecture seule) |
| `subprocess`, `os.system`, `eval`, `exec` | aucun ✅ (l'outil signale `compile()` : c'est `re.compile`, faux positif) | aucun ✅ (idem) | aucun ✅ (idem) |
| Bibliothèques inconnues ou hors stdlib | aucune ✅ (`argparse, csv, ipaddress, re, collections`) | aucune ✅ (`re, sys, pathlib`) | aucune ✅ (`argparse, math, re, collections`) |
| Secrets ou URL en dur | aucun ✅ | aucun ✅ | aucun ✅ |
| Entrées non fiables | IP validées par `ipaddress` (donc pas d'injection CSV via l'IP) ✅ ; noms de comptes non exportés | valeurs comparées, jamais exécutées ✅ | regex ancrée, valeurs affichées seulement ✅ |
| **Décision** | exécutable | exécutable | exécutable |
