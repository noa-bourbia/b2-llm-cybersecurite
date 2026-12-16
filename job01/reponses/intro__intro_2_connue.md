# intro / intro_2_connue

## Prompt

```text
Quel port TCP utilise SSH par défaut ?
```

## Réponse brute du LLM (2 s, 34 mots)

SSH utilise par défaut le **port TCP 22**.

Il est possible de le changer dans la configuration du serveur (directive `Port` dans `/etc/ssh/sshd_config`) et de le préciser côté client avec `ssh -p <port> utilisateur@hôte`.
