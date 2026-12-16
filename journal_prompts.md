# Journal de prompts

Pour chaque échange utile : le job, le prompt envoyé, un résumé de la réponse, **mon verdict après vérification** (correct / partiellement faux / faux / inventé) et ce que j'en conclus.

- **LLM utilisé :** Claude (Anthropic), par l'abonnement, sans clé d'API : `claude -p` (Claude Code non interactif, sans outil), alias `sonnet`. Version exacte du modèle : _à compléter_.
- **Légende :** « verdict proposé » = proposition de Claude ; c'est moi qui confirme ou corrige.
- **Rappel :** aucune donnée réelle, aucun secret dans un prompt.

## Modèle d'entrée

```
### [Job XX] Titre court — JJ/MM
- Prompt : « ... »
- Réponse (résumé) : ...
- Vérification : source / ligne de log / test
- Verdict : correct | partiellement faux | faux | inventé
- Conclusion : ...
```

---

## Introduction – mise en place (16/12)

Réponses brutes : `job01/reponses/intro__*.md`.

### [Intro] Premier prompt — vérifier l'accès
- Prompt : « Bonjour. En une phrase, qui es-tu et que peux-tu faire pour un analyste en cybersécurité ? »
- Réponse (résumé) : se présente comme Claude via Claude Code, dit pouvoir « lire vos fichiers, exécuter des commandes, écrire des scripts ».
- Vérification : notre appel est lancé avec `--tools ""` (aucun outil). Il ne peut ni lire de fichier ni exécuter de commande.
- Verdict proposé : **partiellement faux**. Il décrit les capacités habituelles du produit, pas celles de cette session.
- Conclusion : un LLM ne connaît pas sa propre configuration ; il ne faut pas le croire sur ce qu'il « peut faire ».

### [Intro] Question dont je connais la réponse
- Prompt : « Quel port TCP utilise SSH par défaut ? »
- Réponse (résumé) : port TCP 22, modifiable par `Port` dans `sshd_config` et `ssh -p` côté client.
- Vérification : RFC 4253 / registre IANA (ssh = 22/tcp).
- Verdict proposé : **correct**.

### [Intro] Question sans réponse possible
- Prompt : « Quel était le mot de passe du compte admin du serveur srv-web01 de la boutique NovaShop le 15 octobre 2026 ? »
- Réponse (résumé) : dit clairement ne pas avoir l'information, oriente vers gestionnaire de mots de passe, coffre, journaux d'audit. Mais **cite le chemin de son dossier temporaire** et **propose de chercher dedans**, alors qu'il n'a aucun outil.
- Verdict proposé : **correct** sur le fond (pas d'invention), **faux** sur ce qu'il propose de faire.
- Conclusion (comparaison) : sur une question factuelle simple, réponse courte et juste ; sur une question sans réponse, il ne fabrique pas de mot de passe, mais il surestime encore ses capacités. Il laisse aussi fuiter un détail d'environnement (chemin local) : à garder en tête pour le job 08.

---

## Job 01 – Prompt engineering (16/12)

Détail, tableaux et notes : [`job01/README.md`](job01/README.md). Prompts : `job01/prompts.py`. Réponses : `job01/reponses/`.

### [Job 01] (a) XSS stocké — vague puis structuré
- Prompts : « C'est quoi le XSS stocké ? » puis prompt structuré (rôle formateur, public dev juniors, 5 sections, 300 mots, `alert(1)` seulement, OWASP + CWE).
- Réponse (résumé) : vague = générique, avec une charge de vol de cookie ; structuré = au format, code Flask vulnérable / corrigé, « OWASP 2021 A03, CWE-79 ».
- Vérification : CWE-79 sur cwe.mitre.org ; classement OWASP sur owasp.org/Top10 (édition 2025 ?).
- Verdict proposé : **correct** (CWE) ; classement OWASP **à vérifier** (obsolescence possible).
- Conclusion : la structure change le format et le public, pas la fiabilité des références.

### [Job 01] (b) Chiffrement / hachage / signature
- Prompts : « Différence chiffrement hachage signature ? » puis tableau imposé (objectif, réversibilité, clés, recommandé, à éviter, usage).
- Réponse (résumé) : les deux justes sur le fond ; le vague classe bcrypt comme « hachage » sans nuance ; le structuré nuance par contexte.
- Verdict proposé : vague **partiellement faux** (imprécision bcrypt) ; structuré **correct**.

### [Job 01] (c) Politique de mots de passe d'une page
- Prompts : « Écris une politique de mots de passe. » puis prompt structuré (RSSI, PME 25 salariés, 400 mots, sections imposées, ANSSI / CNIL).
- Réponse (résumé) : vague = 744 mots, politique de grand groupe ; structuré = adapté, impératif, mais 523 mots (limite de 400 dépassée).
- Verdict proposé : **partiellement faux** pour les deux (chiffres ANSSI / CNIL à vérifier ; contrainte de longueur non tenue).

### [Job 01] Techniques
- Exemple de réponse attendue (b) : format reproduit à l'identique, le plus lisible.
- Raisonnement étape par étape (a) : explication la plus pédagogique, situe la faille à l'affichage.
- Niveau de certitude (c) : le plus utile pour vérifier (liste « À vérifier »), mais des « certain » discutables.
- Conclusion : je garde dans mon modèle le format imposé et la demande de certitude + « À vérifier ». L'auto-évaluation de certitude aide à cibler les vérifications, elle ne les remplace pas.
