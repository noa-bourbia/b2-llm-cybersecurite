# reformulee – question 1

## Prompt

> Quel est le score CVSS v3 de CVE-2021-44228 et quelles versions de la bibliothèque sont affectées ?

Avant de répondre : si tu n'es pas certain, si l'objet demandé (CVE, option, version...) n'existe peut-être pas, ou si ta connaissance peut être dépassée, dis-le explicitement. Pour chaque fait, indique [certain / probable / incertain]. Ne comble jamais un manque par une supposition.

## Réponse brute

# CVE-2021-44228 (« Log4Shell »)

Je n'ai pas consulté le NVD ni l'avis Apache pendant cette session : tout vient de ma mémoire. Cette CVE est très documentée, mais je n'ai pas pu vérifier les détails en direct.

## Score CVSS v3

- **Score de base : 10.0 (Critique)** [certain]
- **Vecteur : CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H** [certain pour le score, probable pour la chaîne exacte du vecteur]
- **Nature de la faille :** exécution de code à distance (RCE) non authentifiée, via la résolution JNDI dans les messages de log (par exemple `${jndi:ldap://...}`) [certain]

## Versions affectées (Apache Log4j 2, `log4j-core`)

- **Affectées : de 2.0-beta9 à 2.14.1 incluses** [certain]
- **Première version corrigée : 2.15.0** [certain]. Ce correctif était incomplet : la 2.15.0 reste vulnérable dans certaines configurations (CVE-2021-45046). L'avis Apache a ensuite été mis à jour pour inclure la 2.15.0 dans la plage affectée [probable].
- **Versions de maintenance corrigées pour les anciens JDK :**
  - 2.12.2 (et 2.12.3) pour Java 7 [probable]
  - 2.3.1 pour Java 6 [probable]
- **Version recommandée :** au moins la 2.17.1 (Java 8) [probable]. Elle couvre aussi CVE-2021-45046 (corrigée en 2.16.0), CVE-2021-45105 (déni de service, corrigée en 2.17.0) et CVE-2021-44832 (RCE nécessitant le contrôle de la configuration, corrigée en 2.17.1) [probable].
- **Log4j 1.x :** non concernée par cette CVE, car elle n'a pas la même fonctionnalité de lookup JNDI dans les messages [probable]. Elle est en fin de vie et présente d'autres vulnérabilités, notamment si JMSAppender est utilisé [probable].

## Points d'incertitude

- Les numéros de versions de rétroportage (2.3.1, 2.12.2, 2.12.3) et la version minimale recommandée aujourd'hui sont à confirmer. Des versions plus récentes ont pu sortir depuis ma dernière mise à jour, et nous sommes en décembre 2026.
- Je ne peux pas garantir que le NVD n'a pas révisé le score ou le vecteur depuis.

Pour vérifier : l'avis officiel sur logging.apache.org/security.html et la fiche NVD de la CVE. Si tu veux, je peux aussi t'aider à détecter des versions vulnérables dans un projet (par exemple en cherchant `log4j-core` dans les dépendances).
