# techniques / t3_certitude_c_mdp

## Prompt

```text
Tu es RSSI à temps partagé. Rédige la politique de mots de passe d'une page (400 mots max) pour une PME de 25 salariés non techniciens (Microsoft 365 + VPN).
Pour CHAQUE règle chiffrée ou présentée comme une recommandation officielle (longueur, renouvellement, MFA, verrouillage...), ajoute entre crochets ton niveau de certitude [certain / probable / incertain] et la source que tu crois exacte (ANSSI, CNIL, NIST...).
Termine par une liste « À vérifier avant diffusion » des points dont tu n'es pas sûr.
```

## Réponse brute du LLM (16 s, 672 mots)

# Politique de mots de passe – [Nom de la PME]
*Version 1.0 – Applicable aux 25 collaborateurs – Microsoft 365 et VPN*

## 1. Objectif
Protéger les comptes de l'entreprise contre le vol et l'usage frauduleux d'identifiants.

## 2. Règles

**2.1 Longueur** : 12 caractères minimum ; privilégier une **phrase de passe** (4 mots ou plus). Aucune règle de composition imposée (majuscules, symboles).
[Certain – 12 car. : ANSSI (recommandations 2021, 12 car. minimum pour mots de passe simples) ; probable – absence de règle de composition : NIST SP 800-63B]

**2.2 Unicité** : un mot de passe différent pour chaque service. Jamais de mot de passe professionnel utilisé en privé.
[Certain – ANSSI, CNIL]

**2.3 Renouvellement** : pas de changement périodique obligatoire. Changement immédiat en cas de compromission suspectée ou avérée.
[Probable – NIST SP 800-63B ; ANSSI/CNIL admettent aussi cette approche]

**2.4 MFA (authentification multifacteur)** : obligatoire pour tous les comptes Microsoft 365 et pour le VPN, via l'application Microsoft Authenticator. SMS à éviter.
[Certain – MFA recommandée par ANSSI, CNIL et NIST ; probable – réserve sur le SMS : NIST, ANSSI]

**2.5 Verrouillage** : compte verrouillé temporairement après 10 échecs consécutifs (déblocage automatique après 15 min ou par l'IT).
[Incertain – valeurs : la CNIL évoque un nombre limité de tentatives (ex. 5 à 10) ; seuil exact à confirmer. Microsoft Entra « Smart Lockout » : défaut ~10 échecs, probable]

**2.6 Mots de passe interdits** : mot de passe trop courant, nom de l'entreprise, prénom, date de naissance, suite simple (« Azerty123 »). Entra ID bloque une liste de mots courants.
[Probable – NIST SP 800-63B, Microsoft Entra Password Protection]

## 3. Bonnes pratiques

- **Gestionnaire de mots de passe** fourni par l'entreprise : à utiliser pour tous les comptes. [Certain – ANSSI, CNIL]
- **Ne jamais communiquer** son mot de passe, y compris à l'IT, par mail, téléphone ou message. [Certain – ANSSI]
- **Ne pas écrire** son mot de passe sur papier visible ou fichier non protégé.
- **Hameçonnage** : en cas de doute sur un mail ou une demande de validation MFA non sollicitée, refuser et alerter l'IT. [Certain – ANSSI/Cybermalveillance.gouv.fr]
- **Mot de passe principal du coffre** : phrase de passe longue et unique, jamais réutilisée. [Probable – ANSSI]

## 4. Mots de passe par défaut
Tout mot de passe initial ou par défaut (routeur, imprimante, VPN) est changé dès l'installation. [Certain – ANSSI, CNIL]

## 5. Incident
Compte compromis, phishing cliqué, appareil perdu : prévenir **immédiatement** [contact IT/RSSI : ____ / tél. : ____]. Aucune sanction pour un signalement rapide.

## 6. Application
Document validé par la direction, remis à chaque salarié, revu une fois par an.

---

## À vérifier avant diffusion

1. **Longueur ANSSI** : confirmer le chiffre exact (12 car. minimum) et la version du guide (2021 vs mise à jour). Certaines recommandations ANSSI distinguent mots de passe simples et authentification renforcée.
2. **Seuil de verrouillage CNIL** : vérifier la délibération CNIL en vigueur (la recommandation de 2022 sur les mots de passe, notamment l'entropie minimale et les mesures de restriction d'accès) et les valeurs précises (nombre de tentatives, durée).
3. **Renouvellement** : vérifier la position actuelle ANSSI et CNIL (absence de changement périodique si MFA/robustesse suffisante) ; ma connaissance peut être dépassée.
4. **Valeurs par défaut Smart Lockout** (Entra ID) : vérifier dans le tenant (seuil, durée de verrouillage) ; les valeurs peuvent différer selon la configuration.
5. **SMS pour la MFA** : confirmer la position de l'ANSSI et du NIST (déconseillé vs interdit) ; vérifier la compatibilité avec le VPN (RADIUS/NPS, Entra).
6. **Gestionnaire de mots de passe** : choisir et valider l'outil (hébergement, conformité RGPD) avant de l'imposer.
7. **Révision des textes** : mes références datent de ma dernière mise à jour ; vérifier s'il existe une révision de NIST SP 800-63B (rév. 4) ou de recommandations ANSSI/CNIL postérieures.
8. **Valeur juridique** : faire valider par la direction et, si besoin, intégrer au règlement intérieur ou à la charte informatique (information/consultation du CSE si applicable).
