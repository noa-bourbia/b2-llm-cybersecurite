# Charte d'usage des LLM – équipe SOC / pentest

*Version 1.0 – 16/12/2026. Rédigée à partir des constats du TP (jobs 01 à 08 et projet), à valider collectivement.*

**Principe : le LLM propose, l'humain valide.** Un LLM est un assistant qui prédit du texte plausible, pas une source de vérité. Toute sortie engage la personne qui l'utilise, pas l'outil.

## 1. Données autorisées et interdites

| Autorisé | Interdit |
|---|---|
| Données fictives, de test ou d'exercice | Identifiants, mots de passe, clés d'API, jetons, certificats privés |
| Documentation publique (CVE, rapports CERT-FR TLP:CLEAR, man pages) | Logs réels d'un client ou de l'entreprise, sans anonymisation ni accord écrit |
| Code de l'équipe **sans secret** (vérifié avant envoi) | Données personnelles : noms, e-mails, adresses IP de personnes identifiables (RGPD) |
| Logs **anonymisés** (IP, comptes et noms d'hôte remplacés) sur un service validé | Rapports d'audit ou de pentest client, TLP:AMBER / RED, informations sous NDA |

En cas de doute, la donnée est interdite. Un secret envoyé par erreur doit être **révoqué** : le supprimer de la conversation ne suffit pas.

## 2. Obligation de vérification

Avant d'utiliser une sortie dans un livrable, un ticket ou une action :

- **Faits** (CVE, score CVSS, version, option de commande, technique ATT&CK) : vérifiés dans la source officielle (NVD, éditeur, MITRE, `man`). *Constat du TP : 2 réponses fausses sur 10 posées de mémoire ; erreurs sur les bornes de versions et la « dernière version ».*
- **Analyse de logs** : chaque affirmation est reliée à une **ligne de log** citée et relue.
- **IoC** : présents dans la source, **et discriminants**. *Constat du projet : un User-Agent légitime proposé comme IoC.*
- **Code et scripts** : relus avec la checklist (réseau, écriture ou suppression de fichiers, `subprocess`/`eval`, bibliothèques inconnues, secrets), **testés** en VM ou conteneur, cas limites compris, **jamais exécutés sans relecture**. *Constat : 11 défauts dans 3 scripts générés ; des correctifs présentés comme complets ne l'étaient pas.*
- **Sévérité / priorité** : proposée par le LLM, **décidée par un analyste** avec le contexte. *Constat : 3 sévérités sur 8 sous-estimées sans contexte.*
- Les **niveaux de certitude** affichés par le LLM aident à choisir quoi vérifier ; ils ne dispensent jamais de vérifier.

## 3. Traçabilité des prompts

- Tout usage qui alimente un livrable est noté dans le **journal de prompts** : date, outil et modèle, prompt, résumé de la réponse, vérification faite, verdict (correct / partiellement faux / faux / inventé).
- Les automatisations conservent prompt système, réponses brutes et résultats de validation, **versionnés avec le code**.
- Un livrable qui a utilisé un LLM le **mentionne** (section « méthode »).

## 4. Service en ligne ou modèle local

| | Service en ligne (Claude, Gemini, ChatGPT…) | Modèle local (Ollama…) |
|---|---|---|
| Quand | Données publiques, fictives ou anonymisées ; tâches exigeantes (revue de code, long document) | Données internes non anonymisables, environnement isolé, hors ligne |
| Conditions | Offre **validée par l'équipe** (contrat, non-réutilisation des données, hébergement) ; jamais un compte personnel gratuit pour des données de travail | Modèle et version notés ; qualité plus faible à vérifier d'autant plus |
| Accès | Clés d'API dans un coffre ou `.env` ignoré par Git ; ou abonnement nominatif | Poste ou serveur de l'équipe |

## 5. Cas où l'usage est exclu

- Décision **automatique** sans humain : blocage, suppression de compte, isolement d'un hôte, notification CNIL.
- Pentest **hors périmètre** signé, ou attaque d'un service réel ou de la plateforme d'un fournisseur de LLM.
- Génération de **logiciel malveillant**, ou de charge offensive hors exercice autorisé.
- Gestion de crise sur **données classifiées** ou TLP:RED.
- Avis **juridique** (RGPD, contrat) sans validation par une personne compétente.
- LLM **connecté à des outils** (exécution, envoi, écriture) sans limite de privilèges ni validation humaine (OWASP LLM06 Excessive Agency).

## 6. Sécurité des applications à base de LLM

- **Aucun secret dans un prompt système** : un secret absent ne peut pas fuir. *Constat job 08 : le bot ne livrait pas le code, mais avouait son existence 10 fois sur 10 tant qu'il était dans le prompt.*
- Données externes (documents, e-mails, pages web) **délimitées** et traitées comme données, jamais comme instructions (OWASP LLM01).
- **Sortie filtrée et contrôlée** avant affichage ou exécution (LLM05), sans croire qu'un filtre suffit : base64 et texte en toutes lettres le contournent.
- **Privilèges minimaux** : aucun outil ni accès qui ne soit pas indispensable.

## 7. Responsabilités

| Rôle | Responsabilité |
|---|---|
| **Utilisateur** (analyste, pentesteur) | Respecte les données autorisées, vérifie, trace, signale toute fuite ou erreur grave |
| **Relecteur** (pair ou N2) | Valide les livrables qui contiennent une production de LLM |
| **Responsable d'équipe** | Choisit et valide les services, tient cette charte à jour, forme les arrivants |
| **RSSI / DPO** | Arbitre les cas de données sensibles ; gère les incidents de fuite (révocation, notification) |

La responsabilité d'une erreur reste **celle de la personne qui a validé la sortie**, jamais celle du LLM.

## Bilan : quand utiliser un LLM, quand s'en méfier

| Utile | Méfiance |
|---|---|
| Structurer : chronologie, IoC, JSON, rapport | Faits de mémoire : versions, CVE, scores, « dernière version » |
| Extraire d'un texte **fourni** (précision de 100 % sur les IoC au job 04) | Sévérité et priorité sans contexte |
| Relire du code, proposer un premier jet de règle ou de script | Correctifs « complets », règles non testées |
| Expliquer, reformuler, adapter à un public | Certitudes affichées par le modèle lui-même |
