# Réponse brute du LLM – auth.log

Prompt système et gabarit : voir `lancer_job03.py`.

# Analyse auth.log, srv-web01 (L1–L72)

## 1. Comportements suspects

- **Brute force SSH depuis 203.0.113.45** : 46 « Failed password » entre 02:14:04 et 02:15:54 (L7–L61), soit environ 1 tentative toutes les 2,4 s. La liste de comptes tourne en boucle : admin, root, test, oracle, ubuntu, postgres, user, guest, deploy, git, ftpuser, pi (L7–L20, L21–L34, etc.). 9 lignes « Connection closed … [preauth] » s'y intercalent (L12, L18, L24, L30, L36, L42, L48, L54, L60).
- **Comptes probablement existants** : root (L8, L22, L37, L51) et deploy (L16, L31, L45, L59, L62) n'ont pas la mention « invalid user ». Les autres comptes sont signalés « invalid user ».
- **Compromission de `deploy`** : échec L62, puis « Accepted password » L63 depuis la même IP, et ouverture de session L64 (uid=1003). Le succès intervient 18 s après le dernier échec de la boucle (L61→L63).
- **Création du compte `support`** (shell bash, UID 1004) via sudo par deploy (L65-L66).
- **Ajout de `support` au groupe sudo** (L67).
- **Modification de la crontab de deploy** (L68-L70). Le contenu n'est pas journalisé.
- **Session courte, 4 min 55 s** (L64→L71), avec tout le travail fait en moins de 2 min 30 après la connexion.

Les lignes L1-L6 et L72 sont cohérentes entre elles. L72 reprend l'IP et l'empreinte de clé de L1, et aucune ligne ne prouve une compromission d'alice.

## 2. Chronologie

| Heure | Lignes | Événement |
|---|---|---|
| 14 oct 08:02:11 | L1-L2 | Connexion d'alice par clé depuis 192.0.2.10 (référence) |
| 09:15:02 | L3-L4 | Session cron root, normale |
| 12:40:37 | L5 | alice : `sudo apt update` |
| 17:31:50 | L6 | Fermeture de la session d'alice |
| 15 oct 02:14:04–02:15:54 | L7-L61 | Brute force depuis 203.0.113.45 |
| 02:16:09 | L62 | Échec de deploy |
| 02:16:12 | L63-L64 | Connexion de deploy par mot de passe, session ouverte |
| 02:17:40 | L65-L66 | Création de l'utilisateur `support` |
| 02:17:55 | L67 | `usermod -aG sudo support` |
| 02:18:30–02:18:41 | L68-L70 | Édition de la crontab de deploy |
| 02:21:07 | L71 | Fermeture de la session deploy |
| 08:05:20 | L72 | alice par clé, même IP et même empreinte que L1 |

## 3. IoC

| Type | Valeur | Lignes |
|---|---|---|
| IP source | 203.0.113.45 | L7–L63 |
| Compte compromis | deploy (uid 1003) | L63-L64, L65, L67-L70 |
| Compte créé (persistance) | support (uid 1004, /home/support) | L66-L67 |
| Commande | `useradd -m -s /bin/bash support` | L65 |
| Commande | `usermod -aG sudo support` | L67 |
| Artefact | Crontab de deploy modifiée (contenu inconnu) | L68-L70 |
| Session SSH | sshd[2471], port source 52114 | L63-L64, L71 |
| Noms de comptes sondés | admin, root, test, oracle, ubuntu, postgres, user, guest, deploy, git, ftpuser, pi | L7–L61 |

## 4. Techniques ATT&CK

| ID | Nom | Lignes | Certitude |
|---|---|---|---|
| T1110.001 | Brute Force: Password Guessing | L7–L62 | certain |
| T1110.003 | Brute Force: Password Spraying | L7–L61 | incertain (peu d'essais par compte, mais rotation de comptes) |
| T1078.003 | Valid Accounts: Local Accounts | L63-L64 | certain |
| T1021.004 | Remote Services: SSH | L63-L64 | certain |
| T1136.001 | Create Account: Local Account | L65-L66 | certain |
| T1098 | Account Manipulation | L67 | probable (la commande est tracée, son résultat ne l'est pas) |
| T1053.003 | Scheduled Task/Job: Cron | L68-L70 | probable (modification prouvée, caractère malveillant non prouvé) |

## 5. Règles de détection

```ini
# /etc/fail2ban/filter.d/sshd-bf-custom.conf
[Definition]
failregex = sshd\[\d+\]: Failed password for (invalid user )?\S+ from <HOST> port \d+ ssh2
ignoreregex =

# /etc/fail2ban/jail.d/sshd-bf-custom.local
[sshd-bf-custom]
enabled  = true
filter   = sshd-bf-custom
port     = ssh
logpath  = /var/log/auth.log
backend  = auto
maxretry = 5
findtime = 120
bantime  = 3600
```

Avec ces seuils, le bannissement aurait eu lieu à la 5ᵉ erreur (L11, 02:14:11), bien avant L63. Fail2ban ne détecte pas « échecs puis succès » ni les modifications de comptes ou de crontab. Il faut pour cela auditd ou une règle SIEM.

## 6. Ce que ces logs ne permettent PAS de savoir

- Le contenu de la crontab de deploy (L69) et ce que deploy a exécuté hors sudo, car il n'y a ni historique shell ni auditd.
- Si le mot de passe de deploy a été deviné par ce brute force ou réutilisé (hypothèse). L62-L63 montrent seulement un échec suivi d'un succès.
- Si `support` a un mot de passe ou une clé SSH, et s'il s'est connecté : aucune ligne de connexion ni de `passwd` n'apparaît.
- Si `usermod` a réussi (L67), ni la configuration sudoers de deploy.
- Les connexions éventuellement non journalisées entre L61 et L62 : les PID sshd passent de 2446 à 2471 (hypothèse).
- Une exfiltration, un mouvement latéral ou des fichiers modifiés, faute de logs réseau ou fichiers.
- L'identité ou la géolocalisation de 203.0.113.45 (proxy ou non).
- Un compromis d'alice : L72 est cohérent avec L1, mais l'absence de preuve n'est pas une preuve d'absence.
- Le fuseau horaire et l'année, absents des horodatages. Les autres hôtes ne sont pas couverts.
