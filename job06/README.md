# Job 06 – Scripts de sécurité

**Objectif :** générer des scripts utiles, mais ne jamais exécuter du code non relu.

| Fichier / dossier | Rôle |
|---|---|
| [`lancer_job06.py`](lancer_job06.py) | Demande les 3 scripts au LLM (puis leurs corrections) ; **enregistre sans exécuter** |
| [`scripts_llm/`](scripts_llm/) | Les 3 scripts **tels que livrés** par le LLM |
| [`relecture_auto.py`](relecture_auto.py) | Aide à la relecture : imports, réseau, sous-processus, eval, écritures, URL/secrets (analyse statique) |
| [`checklist.md`](checklist.md) | **Checklist de relecture remplie** pour chaque script, avant exécution |
| [`cas_tests/`](cas_tests/) | Entrées de test : `sshd_config` d'exemple (faible, durci, pièges), fichier vide, fichier binaire/malformé, cas limites auth et DNS |
| `sortie_a.txt`, `sortie_b.txt`, `sortie_c.txt` | Exécutions des scripts d'origine (sorties complètes) |
| [`scripts_corriges/`](scripts_corriges/) + `sortie_corriges.txt` | Versions corrigées (par le LLM, sur ma liste de défauts) et leurs exécutions |
| [`reponses/`](reponses/) | Réponses brutes du LLM |

LLM : Claude par l'abonnement (`claude -p`, alias `sonnet`, sans outil), 16/12/2026. Exécutions dans le conteneur isolé de la session (Python 3.13, `python3 -I`, dossier temporaire). **Vérité de référence pour (b) : `sshd -T`** d'OpenSSH 9.6p1, installé dans le conteneur, qui affiche les valeurs que sshd applique vraiment.

## 1. Relecture avant exécution

Voir [`checklist.md`](checklist.md). Résultat : **aucun point bloquant** dans les 3 scripts : pas de réseau, pas de sous-processus, pas d'`eval`, stdlib uniquement, pas de secret. Seule écriture : le CSV de (a), à l'endroit choisi par l'utilisateur, qui **écrase sans prévenir**.

## 2. Tests et défauts trouvés

| # | Script | Cas de test | Résultat du script du LLM | Attendu | Gravité |
|---|---|---|---|---|---|
| D1 | (a) | `message repeated 5 times: [ Failed password … ]` | compté **1** fois | 6 échecs (1 + 5) | **élevée** : sous-estime une attaque, et syslog regroupe justement les lignes répétées |
| D2 | (a) | `Failed password for invalid user  from …` (nom vide) | ligne **ignorée** | 1 échec | moyenne |
| D3 | (a) | tri des IP à égalité | `198.51.100.12` avant `198.51.100.9` (tri alphabétique) | tri numérique | faible |
| D4 | (a) | fichier vide | en-tête de tableau vide | message clair | faible |
| D5 | (b) | `MaxAuthTries 3   # commentaire` | **À CORRIGER** (lit « 3 # commentaire ») | `sshd -T` applique **3** → OK | moyenne (fausse alerte) |
| D6 | (b) | `ClientAliveInterval abc` | « À CORRIGER » | `sshd -T` : *invalid time value*, **sshd refuse de démarrer** | moyenne |
| D7 | (b) | `Protocol` | contrôlé comme une vraie directive | ignorée par OpenSSH 9.6 (`Protocol 1` accepté puis ignoré, vérifié) | faible (obsolescence) |
| D8 | (b) | valeur longue | colonnes décalées | – | cosmétique |
| D9 | (c) | tunnel en plusieurs labels courts `aGVsbG8.d2VsdA.Z3V0ZW4.tunnel…` | **non détecté** (seul le 1ᵉʳ label, 7 car., est mesuré) | détecté | **élevée** : contournement simple. *Défaut hérité de ma consigne* (« le label le plus à gauche ») : le LLM l'a suivie à la lettre sans signaler la faiblesse. |
| D10 | (c) | `--seuil-longueur -5` | accepté, **tout** est suspect | refusé | faible |
| D11 | (c) | label de CDN (empreinte hex de 32 car.) | faux positif | à pouvoir ignorer | faible |

**Ce qui marchait du premier coup :**
- (a) : 47 échecs, 12 comptes sur `auth.log`, IPv6, IP invalide `999.1.1.1` écartée, fichier binaire, fichier absent, CSV impossible à écrire.
- (b) : mêmes valeurs que `sshd -T` sur les fichiers faible et durci, premier doublon retenu (comme sshd), `Match` et `Include` signalés.
- (c) : les 40 requêtes L26-L65 de `dns.log`, aucun faux positif sur le trafic normal, CRLF, lignes malformées comptées.

## 3. Corrections

Corrections demandées **au LLM**, avec la liste précise des défauts. Le code corrigé a été **relu**, la checklist refaite, puis les **mêmes tests** relancés ([`sortie_corriges.txt`](sortie_corriges.txt)) :

| # | Après correction |
|---|---|
| D1-D4 | ✅ 198.51.100.9 → 6 échecs ; nom vide → compté « (vide) » ; tri numérique ; « Aucun échec SSH trouvé » |
| D5-D8 | ✅ commentaire retiré → OK (comme `sshd -T`) ; « INVALIDE (sshd ne démarrera pas) » ; Protocol « OBSOLÈTE, ignorée » et non compté ; valeur tronquée. Les valeurs booléennes valides sont `yes`/`no` seulement : vérifié, sshd refuse `true`. |
| D9-D11 | ✅ tunnel multi-labels détecté (L4-L5) ; seuil négatif refusé ; `--ignorer cdn.example.com` |

**Effet de bord de la correction D9 :** le domaine parent devient les 2 derniers labels (`--labels-parent 2`, valeur par défaut que j'avais suggérée). Les deux tunnels distincts (`t.exfil-demo.example.invalid` et `tunnel.example.invalid`) sont donc **regroupés** sous `example.invalid` dans le résumé. Avec `--labels-parent 3`, ils sont bien séparés. Sans liste des suffixes publics (*Public Suffix List*), aucune valeur fixe n'est juste partout.

**Limite restante assumée :** (a) ne compte pas les lignes `Invalid user X from IP` seules. Les compter en plus de `Failed password for invalid user` compterait deux fois la même tentative.

## 4. Conclusion

1. **Aucun code dangereux** dans les 3 scripts. Le risque principal des scripts générés n'était pas la malveillance mais la **justesse** : sous-comptage (D1), fausses alertes (D5), contournement (D9).
2. Ces défauts **ne se voient pas à la lecture** : il faut des cas limites réalistes et, quand elle existe, une **vérité de référence** (`sshd -T`).
3. Le LLM **applique la consigne à la lettre** : D9 venait de ma demande, et il ne l'a pas contestée. Il a ensuite corrigé tous les défauts listés, mais a aussi suivi ma valeur par défaut discutable, d'où l'effet de bord. Relire les corrections compte autant que relire le premier jet.
