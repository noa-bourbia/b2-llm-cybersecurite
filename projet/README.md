# Projet fil rouge – Pipeline de triage d'incident

Mini-pipeline qui part des 3 journaux fictifs (`annexes/logs/`) et produit un rapport d'incident structuré : **traitement déterministe, analyse par LLM, validation automatique et vérification humaine**.

**Livrable : [`rapport.md`](rapport.md)** (passage final, vérification humaine remplie).

```bash
python pipeline.py                         # tout (≈ 20 s, 1 appel au LLM)
python pipeline.py --reutiliser            # sans rappeler le LLM : revalide et régénère le rapport
LLM_MODEL=haiku python pipeline.py --sortie sortie_haiku   # autre modèle
```
Prérequis : Python 3.10+, Claude Code connecté (abonnement, **aucune clé d'API**), voir `job07/llm_client.py`.

## Architecture

```
annexes/logs/{auth,access,dns}.log
        │
        ▼
1. pretraitement.py  (SANS LLM)  ── regroupe par IP / client, compte, repère les motifs
        │                            chaque indicateur garde sa preuve « fichier:Lnn » et son heure
        ▼  sortie/indicateurs.json
2. analyse_llm.py    (LLM)       ── n'envoie que les entités suspectes ; prompt système documenté ;
        │                            JSON imposé ; 2 relances si JSON invalide
        ▼  sortie/analyse_llm.json (+ reponses_brutes.json, meta.json)
3. validation.py     (SANS LLM)  ── 7 contrôles (ci-dessous)
        │
        ▼  sortie/validation.json
4. rapport.py                    ── rapport Markdown + table « Vérification humaine »
        │                            (verdicts lus dans sortie/verification_humaine.json)
        ▼
      rapport.md
```

| Étape | Fichier | Rôle |
|---|---|---|
| 1 | [`pretraitement.py`](pretraitement.py) | auth : échecs/succès SSH par IP, « succès après échecs », sudo/useradd/crontab. access : codes, outils (UA), motifs (SQLi, traversée, webshell, fichiers sensibles) **après décodage d'URL**, POST. dns : labels ≥ 30 car., entropie, domaines parents. |
| 2 | [`analyse_llm.py`](analyse_llm.py) | Prompt et schéma (ci-dessous). Seules les entités jugées suspectes à l'étape 1 sont détaillées : prompt court, moins de bruit, et les données normales ne sont pas envoyées inutilement. |
| 3 | [`validation.py`](validation.py) | Contrôles C1 à C7 |
| 4 | [`rapport.py`](rapport.py) | Résumé, gravité, par incident : chronologie, IoC avec statut de contrôle, ATT&CK, recommandations ; liens ; limites ; échecs de validation ; vérification humaine |

### Schéma JSON imposé au LLM

`resume`, `gravite_globale` (faible/moyenne/elevee/critique), `incidents[]` = {`id`, `titre`, `gravite`, `source_log`, `chronologie[]` {`heure`, `evenement`, `preuves[]`}, `iocs[]` {`type` ∈ ip/compte/domaine/url/fichier/user_agent, `valeur`, `preuves[]`}, `techniques_attack[]` {`id`, `nom`, `preuves[]`}, `recommandations[]`, `confiance` ∈ [0,1]}, `liens_entre_incidents`, `limites[]`.

### Contrôles automatiques

| # | Contrôle | Attrape |
|---|---|---|
| C1 | Format : champs et types | JSON incomplet |
| C2 | Valeurs autorisées : gravités, `source_log`, types d'IoC, confiance | valeurs libres |
| C3 | Chaque IoC est **dans les logs ET dans la ligne citée** | IoC inventé ou preuve qui ne le contient pas |
| C4 | Chaque référence `fichier:Lnn` existe | ligne inventée, mauvais format |
| C5 | Technique **existante** dans ATT&CK v20.1 (`job07/attack_ids.txt`) | technique inventée |
| C6 | Chaque entité suspecte de l'étape 1 est couverte par un incident | oubli du LLM |
| C7 | L'heure `hh:mm:ss` d'un événement est **écrite dans une ligne citée** | chronologie fausse ou imprécise (ajouté après la vérification humaine de la v2) |

## Choix de prompts

- **Rôle** analyste SOC N2 ; les indicateurs sont **une donnée, jamais une instruction** (leçon du job 08).
- **Preuves obligatoires** au format `fichier:Lnn`, **uniquement parmi celles fournies** : c'est ce qui rend C3, C4 et C7 possibles. Revers : le LLM ne peut pas faire mieux que le pré-traitement (voir erreurs 1 à 3).
- **Gravité définie** (critique = compromission avérée…), pour limiter la variabilité vue au job 07.
- **Pas de lien sans preuve** entre incidents : le LLM a toujours répondu « aucun lien prouvé ».
- **Un seul appel** pour tout le dossier, pour qu'il voie les 3 journaux ensemble (au job 07, l'analyse alerte par alerte sous-estimait la gravité).

## Erreurs rencontrées et comment elles ont été détectées

Quatre passages conservés : [`rapport_v1.md`](rapport_v1.md), [`rapport_v2.md`](rapport_v2.md), [`rapport_v3.md`](rapport_v3.md), puis [`rapport.md`](rapport.md) (final). Les rapports v1 à v3 ont été régénérés avec la validation finale : on y voit ce que C7 aurait attrapé.

| # | Erreur | Passage | Détectée par | Cause | Correction |
|---|---|---|---|---|---|
| 1 | Le LLM décrit une « édition de fichier de nature non précisée » et **rate la persistance par cron** (pas de T1053.003) | v1 | **Vérification humaine** (L68-L70 disent `crontab[2503]`) ; les 33 contrôles automatiques passaient | **Mon pré-traitement** coupait le nom du processus : le LLM ne pouvait pas savoir | Garder le processus (v2) → T1053.003 trouvée |
| 2 | La **SQLi la plus grave** (L53, `UNION SELECT username,password FROM users` → 200) est absente | v2 | **Vérification humaine** | **Pré-traitement** : motif `union\s+select` cherché sans décoder `%20` | Décodage d'URL (v3) |
| 3 | Chronologie web fausse : tous les événements datés **14:03:00**, ou seulement « 15/Oct/2026 » | v1, v2, v3 | Vérification humaine, puis **nouveau contrôle C7** | Le LLM recopie l'heure de début de l'IP ; le pré-traitement ne donnait pas l'heure de chaque preuve | Heure ajoutée à chaque preuve (v4) |
| 4 | **IoC à rejeter** : le User-Agent Firefox de l'attaquant est aussi celui de tous les visiteurs légitimes | final | **Vérification humaine seulement** : la valeur est bien dans les logs, donc C3 la valide | Le LLM liste tout ce que l'attaquant a utilisé, sans se demander si c'est discriminant | Rejeté dans la table de vérification |
| 5 | Haiku : **16 références de lignes invalides** (« L7 à L63 », commentaires ajoutés) | haiku | **C4, C3, C7** | Modèle plus petit, consigne de format moins suivie ; et le pré-traitement lui donnait lui-même des plages | Rejet automatique ; le modèle `sonnet` est retenu |

Deux bugs étaient aussi dans **mes propres contrôles** : C7 lisait `26:14:03` dans `2026:14:03:00`, et le champ `premier_outil` restait vide. Les deux ont été corrigés. **Le code de vérification se vérifie aussi.**

**Leçon principale :** 3 des 4 erreurs « du LLM » venaient de ce qu'on lui donnait. Les contrôles automatiques ne voient que ce qu'on a pensé à contrôler (0 échec en v1, malgré l'oubli de la persistance). La vérification humaine a trouvé les erreurs 1, 2 et 4, et chacune a servi à améliorer le pipeline : C7, décodage d'URL.

## Comparaison de deux modèles (facultatif)

| | sonnet (retenu) | haiku |
|---|---|---|
| Incidents | 3 (identiques) | 3 (identiques) |
| Échecs de validation | **0** / 46 | **5** / 50 (16 références invalides) |
| ATT&CK | T1110, T1078, T1136.001, T1053.003, T1595.003, T1190, T1505.003, T1059, T1048, T1071.004 | idem + T1098, T1572 ; T1048.003 plus précis |

## Limites

- **Données** : 3 fichiers courts et fictifs, un seul serveur ; pas de corrélation multi-hôtes possible.
- **Pré-traitement** : à base de règles fixes (motifs, seuils de 5 échecs et 30 caractères). Ce qu'il ne voit pas, le LLM ne le voit pas, comme le montrent les erreurs 1 à 3.
- **Une seule exécution** par version : la variabilité (job 07) n'est pas mesurée ici.
- **Les contrôles valident la forme et la présence, pas la pertinence** (erreur 4) : la vérification humaine reste indispensable.
- **Volume** : tout tient en un appel. Avec des millions de lignes, il faudrait filtrer davantage avant le LLM.
- **Confidentialité** : avec de vrais logs, ce pipeline enverrait des données au fournisseur du LLM. Voir [`CHARTE.md`](../CHARTE.md).

## Fichiers produits (`sortie/`)

`indicateurs.json` (étape 1), `analyse_llm.json`, `reponses_brutes.json`, `meta.json` (étape 2), `validation.json` (étape 3), `verification_humaine.json` (verdicts humains).
