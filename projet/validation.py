"""Étape 3 – Validation automatique de la sortie du LLM (sans LLM). Chaque contrôle renvoie des constats précis."""
import re
from pathlib import Path

from analyse_llm import GRAVITES, LOGS, TYPES_IOC

RACINE = Path(__file__).resolve().parent.parent
LIGNES = {f: (RACINE / "annexes" / "logs" / f).read_text(encoding="utf-8").splitlines() for f in LOGS}
IDS_ATTACK = {l.split("\t")[0] for l in (RACINE / "job07" / "attack_ids.txt").read_text(encoding="utf-8").splitlines()
              if l.startswith("T")}
REF = re.compile(r"^(auth\.log|access\.log|dns\.log):L(\d+)$")


def ligne(ref):
    m = REF.match(ref or "")
    if not m:
        return None
    lignes = LIGNES[m[1]]
    n = int(m[2])
    return lignes[n - 1] if 1 <= n <= len(lignes) else None


def valider(analyse, indicateurs):
    """Renvoie (constats, iocs_verifies) ; constats = liste de {controle, statut, detail}."""
    c = []
    ok = lambda ctrl, d="": c.append({"controle": ctrl, "statut": "OK", "detail": d})
    ko = lambda ctrl, d: c.append({"controle": ctrl, "statut": "ÉCHEC", "detail": d})

    # C1 – Format : champs obligatoires et types
    for champ, typ in (("resume", str), ("gravite_globale", str), ("incidents", list), ("limites", list)):
        (ok if isinstance(analyse.get(champ), typ) else ko)("C1 format", f"champ « {champ} »" + ("" if isinstance(analyse.get(champ), typ) else " absent ou mal typé"))
    incidents = analyse.get("incidents") or []

    # C2 – Valeurs autorisées
    for x in [("gravite_globale", analyse.get("gravite_globale"))] + [(f"{i.get('id')}.gravite", i.get("gravite")) for i in incidents]:
        (ok if x[1] in GRAVITES else ko)("C2 valeurs autorisées", f"{x[0]} = {x[1]!r}")
    for i in incidents:
        if i.get("source_log") not in LOGS:
            ko("C2 valeurs autorisées", f"{i.get('id')}.source_log = {i.get('source_log')!r}")
        conf = i.get("confiance")
        if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not 0 <= conf <= 1:
            ko("C2 valeurs autorisées", f"{i.get('id')}.confiance = {conf!r}")
        for ioc in i.get("iocs", []):
            if ioc.get("type") not in TYPES_IOC:
                ko("C2 valeurs autorisées", f"type d'IoC {ioc.get('type')!r}")

    # C3 – IoC présents dans les logs sources, ET dans la ligne citée en preuve
    texte_logs = "\n".join("\n".join(v) for v in LIGNES.values())
    iocs_verifies = []
    for i in incidents:
        for ioc in i.get("iocs", []):
            v = str(ioc.get("valeur", ""))
            preuves = ioc.get("preuves") or []
            dans_logs = v in texte_logs
            dans_preuve = any(v in (ligne(p) or "") for p in preuves)
            statut = "vérifié" if dans_logs and dans_preuve else "absent des logs" if not dans_logs else "preuve ne contient pas la valeur"
            iocs_verifies.append({"incident": i.get("id"), **ioc, "verification": statut})
            (ok if statut == "vérifié" else ko)("C3 IoC dans les logs", f"{i.get('id')} {ioc.get('type')} {v!r} : {statut}")

    # C4 – Toutes les références « fichier:Lnn » existent
    refs = [(i.get("id"), p) for i in incidents for e in i.get("chronologie", []) + i.get("techniques_attack", []) + i.get("iocs", [])
            for p in e.get("preuves", [])]
    mauvaises = [f"{iid} {p}" for iid, p in refs if ligne(p) is None]
    (ok if not mauvaises else ko)("C4 références de lignes", f"{len(refs)} références, invalides : {mauvaises or 'aucune'}")

    # C5 – Techniques ATT&CK existantes (v20.1)
    for i in incidents:
        for t in i.get("techniques_attack", []):
            (ok if t.get("id") in IDS_ATTACK else ko)("C5 ATT&CK existante", f"{i.get('id')} {t.get('id')} {t.get('nom')}")

    # C7 – Cohérence heure / preuve (ajouté après la vérification humaine de la v2) : l'heure hh:mm:ss annoncée
    # pour un événement doit être écrite dans au moins une des lignes citées.
    for i in incidents:
        for e in i.get("chronologie", []):
            h = re.search(r"(?<!\d)\d{2}:\d{2}:\d{2}", str(e.get("heure", "")))  # (?<!\d) : pas « 26:14:03 » dans « 2026:14:03:00 »
            if not h:
                ko("C7 heure / preuve", f"{i.get('id')} « {e.get('heure')} » : heure imprécise (pas de hh:mm:ss)")
            elif not any(h[0] in (ligne(p) or "") for p in e.get("preuves", [])):
                ko("C7 heure / preuve", f"{i.get('id')} {h[0]} absente des lignes citées {e.get('preuves')}")
            else:
                ok("C7 heure / preuve", f"{i.get('id')} {h[0]}")

    # C6 – Couverture : chaque entité jugée suspecte par le pré-traitement (sans IA) apparaît dans un incident
    texte_analyse = str(analyse)
    suspects = [ip for ip, d in indicateurs["auth"]["par_ip"].items() if d["suspect"]] + \
               [ip for ip, d in indicateurs["access"]["par_ip"].items() if d["suspect"]] + \
               [c for c, d in indicateurs["dns"]["par_client"].items() if d["suspect"]]
    oublies = [s for s in suspects if s not in texte_analyse]
    (ok if not oublies else ko)("C6 couverture des suspects", f"{len(suspects)} entités suspectes, oubliées : {oublies or 'aucune'}")
    return c, iocs_verifies
