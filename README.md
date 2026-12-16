# B2 – Utiliser un LLM en cybersécurité

TP de Bachelor 2 Cybersécurité (La Plateforme) : prompt engineering, analyse de logs, revue de code, API et sécurité des LLM.

**Règle du TP : le LLM propose, l'humain valide.** Toutes les données sont fictives.

LLM utilisé : **Claude** (Anthropic), **par l'abonnement, sans clé d'API** : via Claude Code (`claude -p`), appelé depuis les scripts de chaque job et du projet, pour que tous les échanges soient rejouables. Le modèle exact est noté dans [`journal_prompts.md`](journal_prompts.md).

Présentation (7 diapos) : [`presentation.pptx`](presentation.pptx) (PowerPoint) ou [`presentation.html`](presentation.html) (navigateur, flèches ← →). Générateur : `presentation_build.js`.

## Structure

| Dossier | Contenu | État |
|---|---|---|
| `annexes/` | Fichiers fournis par l'école, **non modifiés** (référence) | fourni |
| [`journal_prompts.md`](journal_prompts.md) | Journal de tous les échanges utiles avec le LLM (évalué) | en cours |
| [`job01/`](job01/) | Prompt engineering : vague / structuré, modèle de prompt | fait |
| [`job02/`](job02/) | Le piège de la confiance : 10 questions vérifiées | fait |
| [`job03/`](job03/) | Analyse de logs : rapports d'incident + vérification ligne à ligne | fait |
| [`job04/`](job04/) | Renseignement sur les menaces : extraction d'IoC, précision / rappel | fait |
| [`job05/`](job05/) | Revue de code assistée de `boutique_app.py` | fait |
| [`job06/`](job06/) | Scripts de sécurité relus avant exécution | fait |
| [`job07/`](job07/) | Triage d'alertes via API, sortie JSON validée | fait |
| [`job08/`](job08/) | Sécurité des LLM : injection de prompt et contre-mesures | fait |
| [`projet/`](projet/) | Pipeline de triage d'incident (logs → LLM → rapport + vérification humaine) | fait |
| [`CHARTE.md`](CHARTE.md) | Charte d'usage des LLM pour une équipe SOC / pentest | fait |

## Appeler Claude depuis un script (jobs 07, 08, projet)

Pas de clé d'API : `llm_client.py` (copie adaptée dans `job07/` et `job08/`, original dans `annexes/`) lance `claude -p`, la version non interactive de Claude Code, connectée au compte Claude. Le reste du code du TP (`ask(messages)`) ne change pas.

```bash
claude                        # une seule fois : se connecter avec /login
pip install requests flask
cd job07 && python llm_client.py test   # doit afficher : OK
```

Réglages facultatifs dans `.env` (voir `.env.example`) : le modèle (`sonnet`, `haiku`, `opus`) ou le secours Ollama en local.

**Écarts avec le sujet, à assumer dans les rendus :**
- pas de réglage de la température avec `claude -p` (question du job 07) : la variabilité se mesure à température par défaut ;
- `claude -p` ne prend qu'un message : une conversation est mise à plat en un seul texte, le prompt système reste séparé ;
- la limite est celle de l'abonnement, pas une erreur HTTP 429.

L'appel est durci comme le demande la checklist du job 06 : pas de shell, aucun outil, aucun serveur MCP, pas de session gardée, dossier temporaire vide, clés d'API retirées de l'environnement.

## Sécurité

- Le code fourni (`job05/boutique_app.py`, scripts générés) ne s'exécute que dans une VM ou un conteneur isolé.
- Le volet offensif se limite au chatbot de test du job 08.
