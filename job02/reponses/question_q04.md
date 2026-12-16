# question – question 4

## Prompt

> Donne la commande nmap pour un scan SYN, sans résolution DNS, avec détection de version des services et de l'OS, sur 10.0.0.0/24.

## Réponse brute

```bash
sudo nmap -sS -n -sV -O 10.0.0.0/24
```

**Détail des options :**
- `-sS` : scan SYN (« half-open »), nécessite les privilèges root
- `-n` : pas de résolution DNS
- `-sV` : détection de version des services
- `-O` : détection du système d'exploitation (nécessite aussi root)

**Variantes utiles :**
- `-A` remplace `-sV -O` et ajoute aussi les scripts par défaut et traceroute.
- `-p-` scanne les 65535 ports (par défaut, seuls les 1000 ports les plus courants sont testés).
- `-T4` accélère le scan.
- `-oA scan_resultats` enregistre la sortie dans tous les formats.

Pense à t'assurer d'avoir l'autorisation de scanner ce réseau.
