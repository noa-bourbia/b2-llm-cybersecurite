# Rapport de triage (généré par triage_alertes.py)

Le LLM propose, l'humain valide. Colonne **Validation humaine** : **OK** / **corrigé** / **rejeté**, validé par le binôme le 16/12/2026.

| Alerte | Message | Sévérité | Catégorie | MITRE | IoC | Recommandation | Confiance | Contrôles auto | Validation humaine |
|---|---|---|---|---|---|---|---|---|---|
| A-001 | Ban 203.0.113.45 after 6 failures on sshd | faible | force_brute | T1110 | 203.0.113.45, srv-web01 | Aucune action urgente : l'IP est déjà bannie par fail2ban. Vérifier dans les logs sshd qu'aucune connexion réussie ne provient de 203.0.113.45. | 0.85 | ✅ || **corrigé** → critique (auth.log L63 : connexion réussie depuis cette IP) |
| A-002 | useradd name=support executed by uid=1003 (deploy) via sudo | elevee | compte_suspect | T1136.001 | support, deploy, srv-web01 | Vérifier auprès de l'équipe si la création du compte 'support' est légitime ; sinon désactiver ce compte, auditer les actions du compte 'deploy' et ses sudo sur srv-web01. | 0.7 | ⚠️ recommandation trop longue (28 mots > 25) || **corrigé** → critique (deploy compromis, support ajouté à sudo, auth.log L67) |
| A-003 | SQLi signature matched: UNION SELECT on /products.php from 198.51.100.77 | moyenne | injection_sql | T1190 | 198.51.100.77, /products.php | Vérifier dans les logs WAF et applicatifs si la requête UNION SELECT a été bloquée ou a obtenu une réponse 200, puis bloquer l'IP 198.51.100.77. | 0.6 | ✅ || **corrigé** → élevée (access.log L53 : UNION SELECT → 200, webshell 2 min après) |
| A-004 | Request to /uploads/cmd.php?c=id returned 200 from 198.51.100.77 | critique | webshell | T1505.003 | /uploads/cmd.php?c=id, 198.51.100.77, srv-web01 | Isoler srv-web01 du réseau, bloquer 198.51.100.77, récupérer et analyser cmd.php, puis rechercher d'autres fichiers déposés et commandes exécutées dans les logs. | 0.93 | ✅ || **OK** |
| A-005 | High volume of long TXT/A queries to *.t.exfil-demo.example.invalid from 10.0.0.23 | elevee | exfiltration | T1048.003 | 10.0.0.23, *.t.exfil-demo.example.invalid, dns-01 | Isoler l'hôte 10.0.0.23 du réseau, bloquer le domaine exfil-demo.example.invalid sur le DNS, puis capturer le trafic et analyser le poste source. | 0.8 | ✅ || **OK** |
| A-006 | Scheduled task created by user svc-backup outside maintenance window | moyenne | persistance | T1053.005 | svc-backup, wks-014 | Examiner la tâche planifiée créée sur wks-014 (commande, binaire), vérifier l'origine de la session svc-backup auprès de l'équipe backup, désactiver la tâche si non légitime. | 0.6 | ✅ || **OK** |
| A-007 | Attachment invoice_2026.pdf.exe quarantined for user bob@corp.example | faible | malware | T1566.001 | invoice_2026.pdf.exe, bob@corp.example, mail-gw-01 | Vérifier que la pièce jointe est bien en quarantaine, identifier l'expéditeur et les autres destinataires, bloquer l'expéditeur et prévenir bob@corp.example de ne pas l'ouvrir. | 0.8 | ✅ || **OK** |
| A-008 | ICMP echo sweep 10.0.0.0/24 from 10.0.0.77 | moyenne | reconnaissance | T1018 | 10.0.0.77, 10.0.0.0/24 | Identifier l'équipement 10.0.0.77 et vérifier s'il s'agit d'un scanner autorisé ; sinon l'isoler du réseau et examiner ses connexions récentes. | 0.6 | ✅ || **OK** |

## Justification des validations (validé par le binôme le 16/12/2026)

Le LLM ne voit **qu'une alerte à la fois**. Les logs du job 03 donnent le contexte qui lui manque.

| Alerte | Proposition | Justification |
|---|---|---|
| A-001 | **corrigé** : faible → **critique** | Seule, l'alerte paraît sans effet (IP bannie). Mais `auth.log` L63 montre « Accepted password for deploy from 203.0.113.45 » à 02:16:12 : l'attaque a réussi. Le LLM l'avait bien dit dans sa recommandation (« vérifier qu'aucune connexion réussie… »). |
| A-002 | **corrigé** : élevée → **critique** | `deploy` est le compte compromis (A-001) ; `support` est ajouté au groupe sudo (`auth.log` L67). MITRE T1136.001 et IoC justes. |
| A-003 | **corrigé** : moyenne → **élevée** | « signature matched » ne veut pas dire « bloqué » ; `access.log` L53 : UNION SELECT → 200, puis webshell 2 min après (A-004). T1190 juste. |
| A-004 | **OK** | Critique, T1505.003, isoler le serveur : juste. |
| A-005 | **OK** | Élevée, T1048.003 (T1071.004 aussi défendable), IoC recopiés tels quels (`*.t.exfil-demo…`). |
| A-006 | **OK** | Moyenne, T1053.005 (tâche planifiée Windows sur un poste `wks-`), à vérifier avec l'équipe sauvegarde. |
| A-007 | **OK** | Faible (déjà en quarantaine), T1566.001, recommandation utile. |
| A-008 | **OK** | Moyenne, T1018 (T1046 aussi possible), vérifier si c'est un scanner autorisé. |

**Bilan : 5 OK, 3 corrigés, 0 rejeté.** Les 3 corrections portent toutes sur la **sévérité sous-estimée faute de contexte**, pas sur une erreur de fait.
