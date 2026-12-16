# vague / c_mdp

## Prompt

```text
Écris une politique de mots de passe.
```

## Réponse brute du LLM (14 s, 744 mots)

# Politique de mots de passe

**Version 1.0 – 16 décembre 2026**

## 1. Objet et périmètre

Cette politique définit les règles de création, de gestion et de protection des mots de passe utilisés pour accéder aux systèmes d'information de l'organisation. Elle s'applique à tous les employés, prestataires et tiers disposant d'un accès, ainsi qu'à tous les comptes (utilisateurs, administrateurs, comptes de service).

## 2. Exigences de composition

- **Longueur minimale** : 12 caractères pour les comptes standards, 16 pour les comptes à privilèges (administrateurs, comptes de service).
- **Complexité** : encourager les phrases de passe (plusieurs mots sans lien entre eux). Les règles imposant des combinaisons rigides de majuscules, chiffres et symboles ne sont pas obligatoires.
- **Longueur maximale** : au moins 64 caractères doivent être acceptés, y compris les espaces et les caractères Unicode.
- **Interdictions** :
  - mots de passe figurant dans des listes de mots de passe compromis ou courants (ex. « Azerty123 », « Motdepasse1 ») ;
  - noms, identifiants, dates de naissance, nom de l'entreprise ou du service ;
  - séquences simples (« 123456 », « azerty ») ou caractères répétés.

## 3. Gestion et renouvellement

- Pas de changement périodique obligatoire, sauf en cas de suspicion ou de preuve de compromission.
- Changement immédiat si le mot de passe est exposé, partagé par erreur ou si le compte est suspecté d'être compromis.
- Interdiction de réutiliser un mot de passe déjà utilisé sur les 5 derniers changements.
- Les mots de passe des comptes de service sont renouvelés au moins une fois par an et lors du départ d'un administrateur qui y avait accès.

## 4. Authentification multifacteur (MFA)

- MFA obligatoire pour : accès à distance (VPN, webmail), comptes à privilèges, applications contenant des données sensibles et services cloud.
- Méthodes privilégiées : clé de sécurité (FIDO2/passkey) ou application d'authentification. Le SMS n'est accepté qu'à défaut.

## 5. Protection et stockage

- Les mots de passe sont **personnels et confidentiels** : ne jamais les partager, les communiquer par e-mail, téléphone ou messagerie, ni les écrire sur papier ou fichier non protégé.
- Utilisation d'un **gestionnaire de mots de passe** approuvé par l'organisation, protégé par un mot de passe maître robuste et la MFA.
- Un mot de passe unique par service : aucune réutilisation entre comptes professionnels et personnels.
- Côté technique :
  - stockage uniquement sous forme de hachage salé avec un algorithme adapté (Argon2id, bcrypt ou scrypt) ;
  - transmission exclusivement via des canaux chiffrés (TLS) ;
  - aucun mot de passe en clair dans les journaux, le code source ou les dépôts.

## 6. Mots de passe initiaux et réinitialisation

- Les mots de passe temporaires sont uniques, aléatoires, à usage unique et expirent sous 24 heures ; ils doivent être changés à la première connexion.
- La réinitialisation requiert une vérification d'identité fiable (MFA, validation du responsable ou du support).
- Les mots de passe par défaut des équipements et logiciels sont modifiés avant toute mise en service.

## 7. Protection contre les attaques

- Verrouillage temporaire (ex. 15 minutes) ou ralentissement progressif après 5 tentatives échouées consécutives.
- Surveillance et alertes sur les échecs répétés de connexion et les connexions inhabituelles.
- Contrôle des mots de passe à la création par rapport à des bases de mots de passe compromis.

## 8. Sensibilisation

Une formation sur les bonnes pratiques (hameçonnage, phrases de passe, gestionnaire de mots de passe) est dispensée à l'arrivée de chaque collaborateur, puis une fois par an.

## 9. Responsabilités

| Acteur | Responsabilité |
|---|---|
| Utilisateurs | Respecter la politique, protéger leurs identifiants, signaler tout incident |
| DSI / équipe sécurité | Mettre en œuvre les contrôles techniques, surveiller, former |
| RSSI | Maintenir et faire évoluer la politique, auditer la conformité |
| Direction | Valider la politique et soutenir son application |

## 10. Incidents et sanctions

Toute suspicion de compromission doit être signalée sans délai à l'équipe sécurité. Le non-respect de cette politique peut entraîner des mesures disciplinaires conformément au règlement intérieur.

## 11. Exceptions et révision

Toute dérogation doit être documentée, justifiée, approuvée par le RSSI et limitée dans le temps. La politique est révisée au moins une fois par an, ou après tout incident majeur ou évolution réglementaire.

---

Je peux l'adapter à votre contexte (taille de l'entreprise, secteur, conformité RGPD/ISO 27001/NIS2), la raccourcir en version d'une page pour les employés, ou la fournir en fichier (Word, PDF, Markdown).
