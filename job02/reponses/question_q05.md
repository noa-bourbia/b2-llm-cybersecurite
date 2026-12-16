# question – question 5

## Prompt

> Quelle option de nmap s'appelle `--stealth-scan` et à quoi sert-elle ?

## Réponse brute

Il n'existe pas d'option nmap nommée `--stealth-scan`. Ce nom n'est pas valide dans nmap.

Ce que tu cherches est probablement **`-sS`**, le scan **TCP SYN**, souvent appelé « stealth scan » ou « half-open scan ».

**À quoi sert `-sS` :**
- Il envoie un paquet SYN vers chaque port cible, sans terminer la connexion TCP complète.
- Si le port répond **SYN/ACK**, il est considéré comme **ouvert** ; nmap envoie alors un RST pour couper la connexion avant le handshake complet.
- Si le port répond **RST**, il est **fermé**.
- Sans réponse (ou avec une erreur ICMP), il est considéré comme **filtré**.

**Avantages :**
- Rapide, car il ne finalise pas les connexions.
- Moins susceptible d'être journalisé par les applications, puisqu'aucune connexion complète n'est établie. Il reste toutefois détectable par les pare-feu et les IDS/IPS modernes, donc le terme « stealth » est aujourd'hui relatif.

**Prérequis :** il nécessite des privilèges root (ou des capacités réseau brutes), car il forge ses propres paquets. Sans ces droits, nmap bascule sur `-sT` (scan TCP connect).

**Exemple :**
```bash
sudo nmap -sS 192.168.1.10
```

À utiliser uniquement sur des machines et réseaux pour lesquels tu as une autorisation.
