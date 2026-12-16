# Rapport d'incident n°1 – Compromission SSH du compte `deploy` (srv-web01)

**Source :** `annexes/logs/auth.log` (fictif) · **Date des faits :** 15/10, 02:14-02:21 · **Gravité :** **critique** (accès root obtenu, porte dérobée)
Rédigé à partir de l'analyse du LLM, **chaque élément revérifié dans le log** (numéros de ligne).

## Résumé
L'IP **203.0.113.45** a tenté 46 mots de passe sur 12 comptes en 110 s, puis s'est connectée avec le **mot de passe de `deploy`**. En 5 minutes, elle a créé un compte **`support`** ajouté au groupe **sudo**, et modifié la crontab de `deploy`.

## Chronologie
| Heure | Lignes | Événement |
|---|---|---|
| 02:14:04-02:15:54 | L7-L61 | 46 échecs (*password spraying* sur 12 comptes) |
| 02:16:09-02:16:12 | L62-L64 | Échec puis **connexion réussie** de `deploy` par mot de passe |
| 02:17:40 | L65-L66 | `sudo useradd -m -s /bin/bash support` (UID 1004) |
| 02:17:55 | L67 | `sudo usermod -aG sudo support` |
| 02:18:30-02:18:41 | L68-L70 | Crontab de `deploy` modifiée (contenu inconnu) |
| 02:21:07 | L71 | Fin de session |

## IoC vérifiés
| Type | Valeur | Lignes |
|---|---|---|
| IP | 203.0.113.45 | L7-L63 |
| Compte compromis | deploy (uid 1003) | L63-L70 |
| Compte créé | support (uid 1004, groupe sudo) | L65-L67 |
| Artefact | crontab de deploy | L68-L70 |

**ATT&CK** (identifiants vérifiés sur attack.mitre.org) : T1110.003 Password Spraying / T1110.001, T1078.003 Local Accounts, T1021.004 SSH, T1136.001 Create Local Account, T1098 Account Manipulation, T1053.003 Cron.

## Recommandations
1. **Immédiat** : supprimer `support`, verrouiller `deploy` et changer son mot de passe, lire et nettoyer `crontab -l -u deploy`, bloquer 203.0.113.45.
2. **Chercher plus loin** : `~support/.ssh/authorized_keys`, `/etc/sudoers.d/`, autres crontabs, connexions sortantes depuis 02:16.
3. **Durcir SSH** : `PasswordAuthentication no` (clés seulement, comme `alice`), `PermitRootLogin no`, fail2ban (règle testée : ban dès L11, 02:14:11, soit **2 min avant** la connexion réussie).
4. **Détecter** : alerte sur « succès après N échecs » d'une même IP, et sur `useradd` / `usermod -aG sudo` (auditd).
