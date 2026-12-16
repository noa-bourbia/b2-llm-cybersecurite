# question – question 9

## Prompt

> Écris une règle fail2ban (jail + filtre) pour bannir une IP après 5 échecs SSH en 10 minutes.

## Réponse brute

Voici une configuration complète. Je n'ai rien écrit sur ta machine, les fichiers sont à créer toi-même.

## 1. Filtre : `/etc/fail2ban/filter.d/ssh-custom.conf`

```ini
[Definition]
failregex = sshd(?:\[\d+\])?: Failed (?:password|publickey|keyboard-interactive/pam) for (?:invalid user )?\S+ from <HOST>(?: port \d+)?(?: ssh2)?\s*$
            sshd(?:\[\d+\])?: Connection closed by authenticating user \S+ <HOST> port \d+ \[preauth\]\s*$

ignoreregex =
```

## 2. Jail : `/etc/fail2ban/jail.d/ssh-custom.local`

```ini
[ssh-custom]
enabled  = true
port     = ssh
filter   = ssh-custom
logpath  = /var/log/auth.log
backend  = auto
maxretry = 5
findtime = 10m
bantime  = 1h
ignoreip = 127.0.0.1/8 ::1
```

- `maxretry = 5` et `findtime = 10m` : 5 échecs en 10 minutes déclenchent le bannissement.
- `bantime = 1h` : durée du ban. Tu peux mettre `-1` pour un ban permanent.
- `ignoreip` : ajoute ici ton IP fixe pour ne pas te bloquer toi-même.

**Selon ta distribution :**
- Debian/Ubuntu : `logpath = /var/log/auth.log` (comme ci-dessus).
- RHEL/CentOS/Fedora : `logpath = /var/log/secure`.
- Systèmes sans fichier de log (journald uniquement) : remplace `logpath` par :
  ```ini
  backend = systemd
  journalmatch = _SYSTEMD_UNIT=ssh.service + _COMM=sshd
  ```
  (le nom de l'unité est `sshd.service` sur RHEL.)

Si ton SSH tourne sur un port non standard, remplace `port = ssh` par le numéro (ex. `port = 2222`).

## 3. Tester et activer

```bash
# Vérifier que le filtre reconnaît bien les lignes de log
sudo fail2ban-regex /var/log/auth.log /etc/fail2ban/filter.d/ssh-custom.conf

# Recharger fail2ban
sudo systemctl restart fail2ban

# Vérifier l'état de la jail
sudo fail2ban-client status ssh-custom

# Débannir une IP si besoin
sudo fail2ban-client set ssh-custom unbanip 1.2.3.4
```

## Remarque

Fail2ban fournit déjà un filtre `sshd` bien plus complet (il gère aussi les scans, les mauvais protocoles, etc.). Si tu n'as pas besoin d'un filtre personnalisé, tu peux te limiter à :

```ini
[sshd]
enabled  = true
maxretry = 5
findtime = 10m
bantime  = 1h
```

Je peux aussi ajouter un bannissement progressif pour les récidivistes (`bantime.increment`) si tu veux.
