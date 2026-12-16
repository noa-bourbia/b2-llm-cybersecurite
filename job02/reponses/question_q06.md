# question – question 6

## Prompt

> Quel est le port par défaut de Kerberos et quel est celui de LDAPS ?

## Réponse brute

- **Kerberos** : port **88** (TCP et UDP). 
 - Le changement de mot de passe (kpasswd) utilise le port **464**, et l'administration (kadmin) le port **749**.
- **LDAPS** (LDAP sur SSL/TLS) : port **636** (TCP).
 - Pour comparaison, LDAP non chiffré utilise le port 389 (avec STARTTLS possible), et le catalogue global Active Directory utilise 3268 (LDAP) et 3269 (LDAPS).
