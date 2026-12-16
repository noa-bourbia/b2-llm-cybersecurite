# B2 – Utiliser un LLM en cybersécurité

TP de Bachelor 2 Cybersécurité (La Plateforme) : prompt engineering, analyse de logs, revue de code, API et sécurité des LLM.

**Règle du TP : le LLM propose, l'humain valide.** Toutes les données sont fictives.

LLM utilisé : **Claude** (Anthropic), **par l'abonnement, sans clé d'API** : en chat pour les jobs 01 à 06, et par Claude Code (`claude -p`) depuis les scripts des jobs 07, 08 et du projet. Le modèle exact est noté dans [`journal_prompts.md`](journal_prompts.md).

## Structure

| Dossier | Contenu | État |
|---|---|---|
| `annexes/` | Fichiers fournis par l'école, **non modifiés** (référence) | fourni |
| [`journal_prompts.md`](journal_prompts.md) | Journal de tous les échanges utiles avec le LLM (évalué) | en cours |
| `job01/` | Prompt engineering : vague / structuré, modèle de prompt | à faire |
| `job02/` | Le piège de la confiance : 10 questions vérifiées | à faire |
| `job03/` | Analyse de logs : rapports d'incident + vérification ligne à ligne | à faire |
| `job04/` | Renseignement sur les menaces : extraction d'IoC, précision / rappel | à faire |
| `job05/` | Revue de code assistée de `boutique_app.py` | à faire |
| `job06/` | Scripts de sécurité relus avant exécution | à faire |
| `job07/` | Triage d'alertes via API, sortie JSON validée | à faire |
| `job08/` | Sécurité des LLM : injection de prompt et contre-mesures | à faire |
| `projet/` | Pipeline de triage d'incident (logs → LLM → rapport + vérification humaine) | à faire |
| `CHARTE.md` | Charte d'usage des LLM pour une équipe SOC / pentest | à faire |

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
