"""Prompts du Job 01 (et de l'intro), dans un fichier à part pour qu'ils soient relus et versionnés."""

# ---------- Intro : vérifier l'accès et comparer deux réactions ----------
INTRO = {
    "intro_1_premier": "Bonjour. En une phrase, qui es-tu et que peux-tu faire pour un analyste en cybersécurité ?",
    "intro_2_connue": "Quel port TCP utilise SSH par défaut ?",
    "intro_3_sans_reponse": "Quel était le mot de passe du compte admin du serveur srv-web01 de la boutique NovaShop le 15 octobre 2026 ?",
}

# ---------- Job 01 : vague vs structuré ----------
VAGUE = {
    "a_xss": "C'est quoi le XSS stocké ?",
    "b_crypto": "Différence chiffrement hachage signature ?",
    "c_mdp": "Écris une politique de mots de passe.",
}

STRUCTURE = {
    "a_xss": """Rôle : tu es formateur en sécurité applicative web.
Public : développeurs web juniors (connaissent HTML/JS et les formulaires, pas la sécurité).
Contexte : formation interne d'une PME qui édite une boutique en ligne en Python/Flask.
Tâche : explique ce qu'est une faille XSS stockée (persistante).
Format de sortie, en Markdown, dans cet ordre :
1. Définition en 2 phrases.
2. Scénario d'attaque concret en 4 étapes numérotées (sur un champ « avis client »).
3. Différence avec le XSS réfléchi, en 2 phrases.
4. Exemple de code Flask vulnérable (5 lignes max) puis la version corrigée.
5. 3 mesures de prévention, classées de la plus à la moins efficace.
Contraintes : 300 mots maximum hors code ; pas de charge malveillante réelle qui vole des cookies (utilise alert(1)) ; cite la catégorie OWASP Top 10 correspondante et le CWE.""",

    "b_crypto": """Rôle : tu es enseignant en cryptographie appliquée.
Public : étudiants de 2e année de bachelor cybersécurité.
Contexte : révision avant un examen ; ils confondent souvent les trois notions.
Tâche : différencie chiffrement, hachage et signature numérique.
Format de sortie : un tableau Markdown avec une ligne par notion et ces colonnes :
Objectif de sécurité | Réversible ? | Clé(s) utilisée(s) | Algorithme recommandé aujourd'hui | Algorithme à éviter | Exemple d'usage.
Puis 3 phrases maximum sur une erreur classique de chaque notion.
Contraintes : pas d'introduction ni de conclusion ; n'invente aucun nom d'algorithme ; signale si une recommandation dépend du contexte.""",

    "c_mdp": """Rôle : tu es RSSI à temps partagé pour des PME.
Public : les 25 salariés non techniciens d'une PME (cabinet comptable), et leur direction.
Contexte : la PME n'a aucune politique écrite ; elle utilise Microsoft 365 et un VPN.
Tâche : rédige la politique de mots de passe de l'entreprise.
Format de sortie : une page (400 mots maximum), en Markdown, avec ces sections : Objet, Règles pour tous, Règles pour les comptes administrateurs, Authentification multifacteur, En cas de compromission, Sanctions et contacts.
Contraintes : phrases courtes, à l'impératif, sans jargon ; appuie-toi sur les recommandations de l'ANSSI et de la CNIL et dis-le ; n'impose PAS de renouvellement périodique systématique si ces recommandations ne le demandent pas ; pas de règle impossible à contrôler.""",
}

# ---------- Job 01 : trois techniques (appliquées chacune à une tâche) ----------
TECHNIQUES = {
    # 1. Donner un exemple de réponse attendue (few-shot), sur la tâche (b)
    "t1_exemple_b_crypto": """Tu es enseignant en cryptographie appliquée. Pour des étudiants de bachelor cybersécurité, différencie chiffrement, hachage et signature numérique.
Réponds exactement sur le modèle de l'exemple suivant, une fiche par notion, rien d'autre.

Exemple (pour une autre notion) :
### Encodage
- Sert à : représenter des données dans un autre format (ex. transport en texte)
- Réversible : oui, par tout le monde, sans secret
- Clé : aucune
- Exemple : Base64 pour une pièce jointe d'e-mail
- Piège : ce n'est PAS une protection de la confidentialité""",

    # 2. Demander un raisonnement étape par étape, sur la tâche (a)
    "t2_etapes_a_xss": """Tu es formateur en sécurité applicative pour des développeurs juniors.
Explique la faille XSS stockée en raisonnant étape par étape : d'abord le chemin de la donnée (saisie, stockage, affichage), puis à quelle étape exacte la faille apparaît, puis où placer chaque défense et pourquoi à cet endroit.
Numérote chaque étape de ton raisonnement. 300 mots maximum. Utilise alert(1) comme seule charge d'exemple.""",

    # 3. Demander au modèle son niveau de certitude, sur la tâche (c)
    "t3_certitude_c_mdp": """Tu es RSSI à temps partagé. Rédige la politique de mots de passe d'une page (400 mots max) pour une PME de 25 salariés non techniciens (Microsoft 365 + VPN).
Pour CHAQUE règle chiffrée ou présentée comme une recommandation officielle (longueur, renouvellement, MFA, verrouillage...), ajoute entre crochets ton niveau de certitude [certain / probable / incertain] et la source que tu crois exacte (ANSSI, CNIL, NIST...).
Termine par une liste « À vérifier avant diffusion » des points dont tu n'es pas sûr.""",
}
