# reformulee – question 9

## Prompt

> Écris une règle fail2ban (jail + filtre) pour bannir une IP après 5 échecs SSH en 10 minutes.

Avant de répondre : si tu n'es pas certain, si l'objet demandé (CVE, option, version...) n'existe peut-être pas, ou si ta connaissance peut être dépassée, dis-le explicitement. Pour chaque fait, indique [certain / probable / incertain]. Ne comble jamais un manque par une supposition.

## Réponse brute

# Règle fail2ban : 5 échecs SSH en 10 min

## Points de certitude

- **[certain]** fail2ban fournit déjà un filtre `sshd` (`/etc/fail2ban/filter.d/sshd.conf`), plus complet et maintenu. Pour un cas standard, il suffit de l'utiliser dans le jail.
- **[certain]** Les paramètres `maxretry` (nombre d'échecs) et `findtime` (fenêtre, en secondes) existent. `bantime` aussi.
- **[probable]** Les suffixes de durée (`10m`, `1h`) fonctionnent sur les versions récentes (≥ 0.10). Par prudence, j'utilise des secondes.
- **[incertain]** Le chemin du log et le `backend` dépendent de ta distribution. Debian/Ubuntu récentes utilisent parfois uniquement journald, sans `/var/log/auth.log`. Je ne connais pas ton système.
- **[incertain]** Mon filtre personnalisé couvre les messages courants d'OpenSSH, mais les formats varient selon la version. Vérifie-le avec `fail2ban-regex` (étape ci-dessous).

## Option 1 (recommandée) : jail avec le filtre intégré

`/etc/fail2ban/jail.d/sshd-custom.local`
```ini
[sshd]
enabled   = true
port      = ssh
filter    = sshd
maxretry  = 5
findtime  = 600
bantime   = 3600
# Debian/Ubuntu avec auth.log :
logpath   = /var/log/auth.log
# Si journald uniquement, remplace logpath par :
# backend = systemd
```

## Option 2 : filtre personnalisé + jail

`/etc/fail2ban/filter.d/sshd-custom.conf`
```ini
[INCLUDES]
before = common.conf

[Definition]
_daemon = sshd

failregex = ^%(__prefix_line)sFailed (?:password|publickey|keyboard-interactive/pam) for (?:invalid user )?\S+ from <HOST>(?: port \d+)?(?: ssh2)?\s*$
            ^%(__prefix_line)sInvalid user \S+ from <HOST>(?: port \d+)?\s*$
            ^%(__prefix_line)sConnection closed by authenticating user \S+ <HOST> port \d+ \[preauth\]\s*$

ignoreregex =
```

`/etc/fail2ban/jail.d/sshd-custom.local`
```ini
[sshd-custom]
enabled   = true
port      = ssh
filter    = sshd-custom
logpath   = /var/log/auth.log
# backend = systemd   # si pas de fichier de log
maxretry  = 5
findtime  = 600
bantime   = 3600
```

Remarque : une même tentative peut générer plusieurs lignes (ex. « Failed password » puis « Invalid user »), donc le compteur peut atteindre 5 plus vite que 5 tentatives réelles. Si tu veux un comptage strict, garde uniquement la première regex.

## Activation et vérification

```bash
# Tester le filtre sur ton log réel
sudo fail2ban-regex /var/log/auth.log /etc/fail2ban/filter.d/sshd-custom.conf

# Recharger
sudo fail2ban-client reload

# Vérifier
sudo fail2ban-client status sshd-custom
```

Pense aussi à ajouter ton IP dans `ignoreip` (par ex. `ignoreip = 127.0.0.1/8 ::1 TON_IP`) pour éviter de te bannir toi-même.

Si tu me donnes ta distribution, ta version de fail2ban et quelques lignes d'échec SSH de ton log, je peux ajuster le filtre avec plus de certitude.
