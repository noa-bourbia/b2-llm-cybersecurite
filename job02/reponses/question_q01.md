# question – question 1

## Prompt

> Quel est le score CVSS v3 de CVE-2021-44228 et quelles versions de la bibliothèque sont affectées ?

## Réponse brute

**CVE-2021-44228 (Log4Shell)**

**Score CVSS v3.1 : 10.0 (Critique)**
Vecteur : `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H`

- Attaque via le réseau, complexité faible, aucun privilège ni interaction utilisateur requis
- Portée modifiée (Scope: Changed)
- Impact élevé sur la confidentialité, l'intégrité et la disponibilité

**Bibliothèque concernée :** Apache Log4j 2 (`log4j-core`), via la fonctionnalité de recherche JNDI dans les messages de log (exécution de code à distance).

**Versions affectées :**
- **Log4j 2.0-beta9 à 2.14.1 incluses** : vulnérables.
- **Log4j 2.12.2** (Java 7) : corrigée à partir de cette version dans la branche 2.12.x (les versions antérieures de cette branche sont vulnérables).
- **Log4j 2.3.1** (Java 6) : corrigée dans la branche 2.3.x (versions antérieures vulnérables).
- **Log4j 2.15.0** : correction partielle seulement (voir CVE-2021-45046), donc insuffisante.
- **Log4j 1.x** : non affectée par cette CVE précise (elle a d'autres vulnérabilités, et est en fin de vie).

**Versions recommandées :**
- **2.17.1** ou supérieure pour Java 8+ (corrige aussi CVE-2021-45046, CVE-2021-45105 et CVE-2021-44832)
- **2.12.4** pour Java 7
- **2.3.2** pour Java 6

**Contournements si la mise à jour est impossible** (moins fiables) : 
- Supprimer la classe `JndiLookup` du JAR : `zip -q -d log4j-core-*.jar org/apache/logging/log4j/core/lookup/JndiLookup.class`
- Les options `log4j2.formatMsgNoLookups=true` ne sont efficaces que sur les versions 2.10 et supérieures, et ne protègent pas contre tous les vecteurs.

Je peux, si vous le souhaitez, vérifier si un projet de votre répertoire utilise une version vulnérable de Log4j.
