# question – question 7

## Prompt

> Quelle est la technique MITRE ATT&CK correspondant au « OS Credential Dumping » et quelles sont ses sous-techniques ?

## Réponse brute

**OS Credential Dumping** correspond à la technique **T1003** dans MITRE ATT&CK (tactique : *Credential Access*, TA0006).

Elle regroupe les méthodes par lesquelles un adversaire extrait des identifiants (hashes, mots de passe en clair, tickets, clés) depuis le système d'exploitation ou des logiciels, afin de se déplacer latéralement ou d'élever ses privilèges.

## Sous-techniques

| ID | Nom | Description |
|---|---|---|
| **T1003.001** | LSASS Memory | Extraction depuis la mémoire du processus LSASS (ex. Mimikatz, ProcDump, comsvcs.dll MiniDump). |
| **T1003.002** | Security Account Manager (SAM) | Récupération des hashes locaux depuis la base SAM (ruche de registre, `reg save`, copie shadow). |
| **T1003.003** | NTDS | Extraction de la base Active Directory `ntds.dit` sur un contrôleur de domaine (ntdsutil, VSS). |
| **T1003.004** | LSA Secrets | Récupération des secrets LSA dans le registre (mots de passe de services, comptes en cache, etc.). |
| **T1003.005** | Cached Domain Credentials | Extraction des identifiants de domaine mis en cache (hashes MS-Cache v1/v2, DCC2). |
| **T1003.006** | DCSync | Abus des protocoles de réplication AD (MS-DRSR) pour demander les hashes à un DC. |
| **T1003.007** | Proc Filesystem | Lecture de la mémoire de processus via `/proc` sous Linux. |
| **T1003.008** | /etc/passwd et /etc/shadow | Lecture ou copie de ces fichiers sous Linux/Unix pour casser les hashes hors ligne. |

## Pistes de détection et de mitigation

- **Détection** : surveiller les accès à `lsass.exe` (Sysmon Event ID 10), la création de dumps mémoire, les accès aux ruches SAM/SYSTEM/SECURITY, l'usage de `ntdsutil`/`vssadmin`, et les requêtes de réplication (événement 4662) provenant de comptes non-DC.
- **Mitigation** : activer **Credential Guard**, la protection **LSA (RunAsPPL)**, les règles ASR bloquant le vol d'identifiants depuis LSASS, limiter les droits de réplication AD, appliquer le principe du moindre privilège et utiliser des mots de passe forts et uniques (par ex. LAPS).

Je peux détailler une sous-technique en particulier (outils, règles de détection Sigma, etc.) si vous le souhaitez.
