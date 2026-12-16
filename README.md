# B2 – Utiliser un LLM en cybersécurité

TP de Bachelor 2 Cybersécurité (La Plateforme) : prompt engineering, analyse de logs, revue de code, API et sécurité des LLM.

**Règle du TP : le LLM propose, l'humain valide.** Toutes les données sont fictives.

LLM utilisé : **Claude** (Anthropic), en chat pour les jobs 01 à 06, et par API pour les jobs 07 et 08 et le projet. Le modèle exact est noté dans [`journal_prompts.md`](journal_prompts.md).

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

## Configuration de l'API (jobs 07, 08, projet)

```bash
cp .env.example .env      # puis remplir la clé et le modèle
git check-ignore -v .env  # doit afficher une ligne : .env n'ira jamais sur GitHub
pip install requests flask
```

Aucune clé d'API, aucun secret dans le dépôt, historique compris.

## Sécurité

- Le code fourni (`job05/boutique_app.py`, scripts générés) ne s'exécute que dans une VM ou un conteneur isolé.
- Le volet offensif se limite au chatbot de test du job 08.
