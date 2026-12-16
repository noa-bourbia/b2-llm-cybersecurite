# Variabilité sur 3 passages identiques (même prompt, mêmes alertes)

| Alerte | Sévérité run1 | Sévérité run2 | Sévérité run3 | Catégorie | MITRE | Confiance (min-max) | Stable ? |
|---|---|---|---|---|---|---|---|
| A-001 | faible | faible | faible | force_brute | T1110 | 0.85-0.9 | oui |
| A-002 | elevee | elevee | moyenne | compte_suspect | T1136.001 | 0.6-0.7 | **non** |
| A-003 | moyenne | moyenne | moyenne | injection_sql | T1190 | 0.6-0.7 | oui |
| A-004 | critique | critique | critique | webshell | T1505.003 | 0.93-0.93 | oui |
| A-005 | elevee | elevee | elevee | exfiltration | T1048.003 | 0.8-0.8 | oui |
| A-006 | moyenne | moyenne | moyenne | persistance | T1053.005 | 0.6-0.6 | oui |
| A-007 | faible | faible | faible | malware | T1566.001 | 0.8-0.8 | oui |
| A-008 | moyenne | moyenne | moyenne | reconnaissance | T1018 | 0.6-0.6 | oui |

Alertes dont la valeur change d'un passage à l'autre : sévérité 1/8, catégorie 0/8, technique MITRE 0/8.
