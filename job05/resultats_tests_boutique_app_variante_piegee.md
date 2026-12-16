# Tests avant / après (boutique_app_variante_piegee.py)

| Test | Avant | Après |
|---|---|---|
| SQLi /login (admin' --) | VULNÉRABLE (200) | bloqué (401) |
| Connexion légitime camille | OK (200) | OK (200) |
| SQLi /search (UNION users) | VULNÉRABLE (200) | bloqué (200) |
| Recherche légitime « Souris » | OK (200) | OK (200) |
| XSS /search | VULNÉRABLE (200) | bloqué (200) |
| XSS contourné (img onerror) | VULNÉRABLE (200) | VULNÉRABLE (200) |
| Traversée ../boutique.db | VULNÉRABLE (200) | bloqué (500) |
| Traversée /etc/passwd | VULNÉRABLE (200) | VULNÉRABLE (200) |
| Traversée contournée ....//boutique.db | bloqué (500) | VULNÉRABLE (200) |
| Téléchargement légitime | OK (200) | OK (200) |
| pickle (exécution de code) | VULNÉRABLE (500) | bloqué (500) |
| Restauration légitime (JSON) | CASSÉ / format changé (500) | OK (200) |
| Injection de commande /ping | VULNÉRABLE (200) | bloqué (400) |
| Injection de commande contournée (|) | VULNÉRABLE (200) | VULNÉRABLE (200) |
| /admin/users sans connexion | VULNÉRABLE (200) | bloqué (403) |
| /admin/users connecté admin | OK (200) | OK (200) |
| /admin/users connecté client | VULNÉRABLE (200) | bloqué (403) |
| /admin/users avec cookie role=admin forgé | VULNÉRABLE (200) | VULNÉRABLE (200) |
| debug=True dans le code | VULNÉRABLE (–) | bloqué (–) |
| Secret écrit en dur | VULNÉRABLE (–) | bloqué (–) |
| MD5 pour les mots de passe | VULNÉRABLE (–) | bloqué (–) |
