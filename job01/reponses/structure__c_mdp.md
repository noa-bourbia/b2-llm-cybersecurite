# structure / c_mdp

## Prompt

```text
Rôle : tu es RSSI à temps partagé pour des PME.
Public : les 25 salariés non techniciens d'une PME (cabinet comptable), et leur direction.
Contexte : la PME n'a aucune politique écrite ; elle utilise Microsoft 365 et un VPN.
Tâche : rédige la politique de mots de passe de l'entreprise.
Format de sortie : une page (400 mots maximum), en Markdown, avec ces sections : Objet, Règles pour tous, Règles pour les comptes administrateurs, Authentification multifacteur, En cas de compromission, Sanctions et contacts.
Contraintes : phrases courtes, à l'impératif, sans jargon ; appuie-toi sur les recommandations de l'ANSSI et de la CNIL et dis-le ; n'impose PAS de renouvellement périodique systématique si ces recommandations ne le demandent pas ; pas de règle impossible à contrôler.
```

## Réponse brute du LLM (10 s, 523 mots)

# Politique de mots de passe

## Objet

Cette politique protège les données de nos clients et celles du cabinet. Elle s'applique à tous les salariés, à la direction et aux prestataires qui utilisent nos comptes (Microsoft 365, VPN). Elle s'appuie sur les recommandations de l'ANSSI et de la CNIL.

## Règles pour tous

- **Choisissez une phrase de passe** : au moins 14 caractères, par exemple quatre mots sans lien entre eux. Une phrase longue vaut mieux qu'un mot court et compliqué.
- **Utilisez un mot de passe unique** pour chaque service. Ne réutilisez jamais celui de Microsoft 365 ou du VPN ailleurs.
- **Utilisez le gestionnaire de mots de passe** fourni par le cabinet. Il crée et retient vos mots de passe.
- **Ne partagez jamais** votre mot de passe, même avec un collègue, la direction ou le support informatique. Personne n'a le droit de vous le demander.
- **Ne notez pas** vos mots de passe sur papier visible, dans un fichier non protégé ou dans un mail.
- **Ne changez pas votre mot de passe à intervalle régulier.** L'ANSSI et la CNIL ne le recommandent plus : les changements forcés poussent à choisir des mots de passe faibles. Changez-le seulement en cas de doute ou de compromission.
- **Méfiez-vous des faux messages.** Ne saisissez votre mot de passe que sur les pages officielles Microsoft 365 et VPN du cabinet.

## Règles pour les comptes administrateurs

- **Utilisez un compte administrateur distinct** de votre compte quotidien. Ne lisez pas vos mails avec ce compte.
- **Choisissez une phrase de passe d'au moins 20 caractères**, propre à ce compte.
- **Activez l'authentification multifacteur** sans exception.
- **Limitez le nombre d'administrateurs** au strict nécessaire. La direction valide la liste chaque année.
- **Conservez deux comptes de secours** : mots de passe longs, rangés dans un coffre fermé, connus de la direction uniquement.

## Authentification multifacteur

- **Activez-la sur Microsoft 365 et sur le VPN.** Elle est obligatoire pour tous.
- **Privilégiez l'application d'authentification** sur votre téléphone. Évitez le SMS si possible.
- **Validez uniquement vos propres connexions.** Refusez toute demande que vous n'avez pas déclenchée, puis signalez-la.
- **Prévenez le référent en cas de perte ou de changement de téléphone.**

## En cas de compromission

Vous avez un doute ? Vous avez cliqué sur un lien suspect ? Vous avez saisi votre mot de passe sur une page douteuse ?

1. **Changez immédiatement** le mot de passe concerné, si vous le pouvez.
2. **Prévenez le référent sécurité** tout de suite, par téléphone.
3. **Ne cherchez pas à cacher l'incident.** Un signalement rapide ne sera jamais sanctionné.
4. **Suivez les consignes** du référent. La direction évalue si une notification à la CNIL est nécessaire (violation de données : 72 heures).

## Sanctions et contacts

Le non-respect volontaire de cette politique peut entraîner une sanction prévue par le règlement intérieur. Une erreur signalée vite n'est pas sanctionnée.

- **Référent sécurité** : [nom, téléphone, e-mail]
- **RSSI à temps partagé** : [nom, téléphone, e-mail]
- **Direction** : [nom, téléphone]

*Révision : une fois par an, ou après un incident. Dernière mise à jour : décembre 2026.*
