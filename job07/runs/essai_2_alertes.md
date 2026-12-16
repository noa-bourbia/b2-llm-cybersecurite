# Rapport de triage (généré par triage_alertes.py)

Le LLM propose, l'humain valide. Colonne **Validation humaine** à remplir : **OK** / **corrigé** (+ correction) / **rejeté** (+ raison).

| Alerte | Message | Sévérité | Catégorie | MITRE | IoC | Recommandation | Confiance | Contrôles auto | Validation humaine |
|---|---|---|---|---|---|---|---|---|---|
| A-001 | Ban 203.0.113.45 after 6 failures on sshd | faible | force_brute | T1110 | 203.0.113.45, srv-web01 | Aucune action urgente : fail2ban a déjà bloqué l'IP. Vérifier dans les logs sshd qu'aucune connexion réussie n'a eu lieu depuis 203.0.113.45. | 0.85 | ✅ |  |
| A-002 | useradd name=support executed by uid=1003 (deploy) via sudo | elevee | compte_suspect | T1136.001 | support, deploy, srv-web01 | Vérifier avec l'équipe qui a lancé useradd 'support' via le compte deploy à 02:17 UTC ; sinon désactiver le compte, auditer sudo et la session de deploy. | 0.7 | ✅ |  |
