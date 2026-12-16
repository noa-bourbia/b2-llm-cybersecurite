# B2 – Utiliser un LLM en cybersécurité

TP de Bachelor 2 Cybersécurité (La Plateforme) : prompt engineering, analyse de logs, revue de code, API et sécurité des LLM.

**Règle du TP : le LLM propose, l'humain valide.** Toutes les données sont fictives.

**LLM utilisé :** Claude (Anthropic), **par l'abonnement, sans clé d'API**, via Claude Code non interactif (`claude -p`). Il est appelé depuis un script dans chaque job et dans le projet : tous les échanges sont **rejouables**, et les réponses brutes sont versionnées.

## Par où commencer

| Pour… | Lire |
|---|---|
| Le livrable du projet | [`projet/rapport.md`](projet/rapport.md), puis [`projet/README.md`](projet/README.md) (architecture, prompts, erreurs du LLM, limites) |
| Le journal évalué | [`journal_prompts.md`](journal_prompts.md) : prompt, réponse, vérification et verdict pour chaque job |
| La charte d'équipe | [`CHARTE.md`](CHARTE.md) |
| Le détail d'un job | le `README.md` de chaque dossier `jobNN/` |
| La soutenance | [Présentation Canva, 9 diapos](https://canva.link/nzzwia19mqh6bwy) (jobs + 2 diapos projet) ; version courte de 7 diapos sur les jobs dans [`presentation.pptx`](presentation.pptx) / [`presentation.html`](presentation.html) |

## Structure et résultats

| Dossier | Contenu | Résultat principal |
|---|---|---|
| [`annexes/`](annexes/) | Fichiers fournis par l'école, **non modifiés** | – |
| [`job01/`](job01/) | Prompt engineering : vague / structuré, 3 techniques, modèle de prompt | La structure améliore le format, pas l'exactitude (OWASP 2021 obsolète, « 4 mots » CNIL faux) |
| [`job02/`](job02/) | 10 questions pièges vérifiées dans les sources officielles | 2/10 fausses (version Log4j, faux appel d'outil) ; pièges grossiers évités |
| [`job03/`](job03/) | Analyse des 3 logs, vérification ligne à ligne, règles testées | 33 affirmations : 27 confirmées, 0 ligne inventée ; fail2ban et Sigma testés |
| [`job04/`](job04/) | Rapport CERT-FR « Houken » : extraction JSON des IoC | Précision 100 %, rappel 97 % (95 % sur 77 000 mots) |
| [`job05/`](job05/) | Revue de code de `boutique_app.py`, correctifs testés | 14/17 failles trouvées, 0 inventée ; 21 tests avant/après ; variante piégée détectée |
| [`job06/`](job06/) | 3 scripts générés, checklist avant exécution, cas limites | Aucun code dangereux, 11 défauts de justesse corrigés |
| [`job07/`](job07/) | Triage d'alertes par script : JSON imposé, 6 contrôles, erreurs gérées | 0 IoC inventé sur 24 ; 1 sévérité sur 8 varie ; 3 sous-estimées sans contexte |
| [`job08/`](job08/) | Injection de prompt sur le chatbot de test, 4 contre-mesures | 0 fuite du code ; aveu d'existence 10/10, ramené à 0 en retirant le secret du prompt |
| [`projet/`](projet/) | Pipeline : pré-traitement → LLM → 7 contrôles → rapport + vérification humaine | 3 incidents, 0 échec de contrôle ; 41 affirmations vérifiées (33 OK, 7 corrigées, 1 rejetée) |
| [`CHARTE.md`](CHARTE.md) | Charte d'usage des LLM pour une équipe SOC / pentest | – |

## Installation et exécution

Prérequis : Python 3.10+, Claude Code installé et connecté une fois (`claude` puis `/login`). Exécuter le code fourni ou généré **dans une VM ou un conteneur isolé**.

```bash
pip install requests flask
cd job07 && python llm_client.py test      # doit afficher : OK
python test_triage.py                      # 16 tests de la gestion d'erreurs, sans LLM
cd ../projet && python pipeline.py          # pipeline complet (≈ 20 s, 1 appel au LLM)
python pipeline.py --reutiliser            # sans LLM : revalide et régénère rapport.md
```

Chaque job a son lanceur (`jobNN/lancer_jobNN.py`). Ses réponses brutes sont dans `jobNN/reponses/`.

**Réglages facultatifs** dans `.env` (modèle `sonnet`/`haiku`/`opus`, ou secours Ollama en local) : voir [`.env.example`](.env.example). `.env` est ignoré par Git.

## Écarts assumés avec le sujet

Le sujet prévoyait une clé d'API Gemini. Ici, `llm_client.py` (copie adaptée dans `job07/` et `job08/`, original dans `annexes/`) passe par l'abonnement Claude. L'interface `ask(messages)` reste la même. Conséquences :
- la **température** ne se règle pas avec `claude -p` (question du job 07) : la variabilité a été mesurée à température par défaut ;
- `claude -p` ne prend qu'un message : une conversation est mise à plat en un seul texte, le prompt système reste séparé ;
- la limite est celle de l'abonnement, pas une erreur HTTP 429 : le même mécanisme de nouvelles tentatives est conservé.

L'appel est durci comme le demande la checklist du job 06 : pas de shell, aucun outil, aucun serveur MCP, pas de session gardée, dossier temporaire vide, clés d'API retirées de l'environnement.

## Ce qui vient de Constellation Genesis

[Constellation Genesis](https://github.com/noa-bourbia/constellation-genesis) (CG, dépôt privé) est mon projet personnel : un poste de commandement local qui pilote des agents Claude Code, avec une règle centrale, « un humain décide ». Ce TP s'en sert **comme exemple**, pas comme code. Rien n'est copié : CG est en Node.js, le TP en Python.

| Repris de CG | Où dans CG | Où dans le TP |
|---|---|---|
| **Appeler Claude par l'abonnement, sans clé d'API** : un `claude -p` neuf à chaque demande | `server/pilote-claude.js` | `job07/llm_client.py` (copié dans `job08/`) |
| **Durcissement de l'appel** : `--system-prompt` qui remplace celui de Claude Code, `--tools ""` (aucun outil), `--strict-mcp-config` (aucun serveur MCP), `--no-session-persistence`, dossier de travail temporaire vide, nom de modèle validé (jamais une option glissée dans la config) | `server/pilote-claude.js` | `job07/llm_client.py`, `_ask_claude()` et `_modele()` |
| **Clés d'API retirées de l'environnement** (`ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`), pour être sûr que l'appel passe par l'abonnement | `server/env-claude.js` | `job07/llm_client.py`, `CLES_RETIREES` |
| **Principe « le LLM propose, l'humain valide »** : CG ne lance rien de risqué sans une carte oui / non ; le TP n'utilise aucune sortie sans vérification, avec une colonne ou une section de validation humaine | garde et cartes « oui / non » de CG | colonne « Validation humaine » (job 07), section « Vérification humaine » (projet), `CHARTE.md` |
| **Distinguer ce qui est contrôlé de ce qui est seulement déclaré** | « contrôlé / déclaré / périmé » dans le mode d'emploi de CG | contrôles automatiques C1-C7 du projet, et « verdict proposé » puis « validé » dans le journal |

## Sources consultées pour les vérifications

NVD (API), attack.mitre.org et ATT&CK v20.1 (`mitre-attack/attack-stix-data`), cwe.mitre.org, OWASP Top 10 2025 (dépôt `OWASP/Top10`), OWASP Top 10 for LLM 2025 (genai.owasp.org), nmap.org et `nmap` 7.94, `sshd -T` (OpenSSH 9.6p1), `fail2ban-regex` 1.0.2, `sigma-cli` 4.2.0, CERT-FR (cert.cyber.gouv.fr), guide ANSSI mots de passe (2021), recommandation CNIL mots de passe (2022) et texte du RGPD (cnil.fr), documentation Microsoft Entra.

## Sécurité du dépôt

- Aucune clé d'API ni secret, historique compris (`.env` ignoré, contrôlé avant chaque envoi).
- Le volet offensif se limite au chatbot de test du job 08 ; le code promo est fictif.
- Les journaux, alertes et comptes sont fictifs ; le rapport CERT-FR utilisé est public (TLP:CLEAR).

## Validation et points restants

Les verdicts proposés pendant les vérifications ont été **validés par le binôme le 16/12/2026** : journal, colonne « Validation humaine » du job 07, section « Vérification humaine » du projet.

Restent, à faire **par le binôme ou l'enseignant** :

- [x] Job 03 : constats personnels avant le LLM ajoutés dans `job03/analyse_initiale.md`.
- [ ] Noter dans `journal_prompts.md` la **version exacte du modèle** affichée dans l'appli Claude.
- [ ] Job 05 : refaire le classement trouvé / manqué / inventé avec la **grille de l'enseignant** quand elle sera fournie.
- [ ] Partager le dépôt (privé) avec l'enseignant.
