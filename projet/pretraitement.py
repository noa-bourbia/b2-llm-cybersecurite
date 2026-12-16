"""Étape 1 – Pré-traitement SANS LLM : lecture des 3 logs, regroupement par IP, indicateurs simples.

Chaque indicateur garde ses preuves au format « fichier:Lnn », pour que la suite (LLM, validation, humain) puisse
toujours revenir à la ligne source.
"""
import math
import re
from urllib.parse import unquote
from collections import Counter, defaultdict
from pathlib import Path

LOGS = Path(__file__).resolve().parent.parent / "annexes" / "logs"

SSH_ECHEC = re.compile(r"sshd\[\d+\]: (?:message repeated (\d+) times: \[ ?)?Failed \S+ for (?:invalid user )?(\S*) from (\S+) port")
SSH_OK = re.compile(r"sshd\[\d+\]: Accepted (\S+) for (\S+) from (\S+) port")
SUDO = re.compile(r"sudo:\s+(\S+) : .*COMMAND=(.+)$")
ACCESS = re.compile(r'^(\S+) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) [^"]*" (\d{3}) (\d+) "[^"]*" "([^"]*)"$')
DNS = re.compile(r"^(\S+ \S+) client=(\S+) query=(\S+) type=(\S+)$")
OUTILS = ("sqlmap", "gobuster", "nikto", "nmap", "dirb", "wfuzz", "hydra", "curl", "python-requests")
MOTIFS_WEB = {"injection_sql": r"union\s+select|information_schema|sleep\(|'", "traversee": r"\.\./|%2e%2e",
              "webshell": r"cmd\.php|[?&](c|cmd|exec)=", "fichier_sensible": r"\.env|\.git/|backup\.|\.bak|\.sql"}


def lire(nom):
    return (LOGS / nom).read_text(encoding="utf-8", errors="replace").splitlines()


def entropie(s):
    n = len(s)
    return -sum(c / n * math.log2(c / n) for c in Counter(s).values()) if n else 0.0


def auth():
    ips = defaultdict(lambda: {"echecs": 0, "comptes_vises": set(), "succes": [], "premiere": None, "derniere": None, "preuves": []})
    actions = []
    for n, l in enumerate(lire("auth.log"), 1):
        ref, heure = f"auth.log:L{n}", l[:15]
        if m := SSH_ECHEC.search(l):
            d = ips[m[3]]
            d["echecs"] += int(m[1]) if m[1] else 1
            d["comptes_vises"].add(m[2] or "(vide)")
        elif m := SSH_OK.search(l):
            d = ips[m[3]]
            d["succes"].append({"compte": m[2], "methode": m[1], "heure": heure, "preuve": ref})
        elif m := SUDO.search(l):
            actions.append({"type": "sudo", "compte": m[1], "commande": m[2].strip(), "heure": heure, "preuve": ref})
            continue
        elif "useradd" in l or "crontab" in l or "usermod" in l:
            # v2 : on garde le nom du processus (« crontab[2503]: ... »). La v1 le coupait, et le LLM ne pouvait
            # plus savoir qu'il s'agissait d'une crontab (erreur trouvée à la vérification humaine, voir README).
            processus, _, texte = l[16:].split(" ", 1)[1].partition(": ")
            actions.append({"type": "systeme", "processus": re.sub(r"\[\d+\]$", "", processus), "texte": texte,
                            "heure": heure, "preuve": ref})
            continue
        else:
            continue
        d["premiere"] = d["premiere"] or heure
        d["derniere"] = heure
        d["preuves"].append(ref)
    resultat = {}
    for ip, d in ips.items():
        succes_apres_echecs = bool(d["succes"]) and d["echecs"] > 0
        resultat[ip] = {"echecs_ssh": d["echecs"], "comptes_vises": sorted(d["comptes_vises"]), "connexions_reussies": d["succes"],
                        "succes_apres_echecs": succes_apres_echecs, "premiere": d["premiere"], "derniere": d["derniere"],
                        "preuves": f"{d['preuves'][0]} à {d['preuves'][-1]}" if d["preuves"] else "",
                        "suspect": d["echecs"] >= 5 or succes_apres_echecs}
    return resultat, actions


def access():
    ips = defaultdict(lambda: {"requetes": 0, "codes": Counter(), "outils": set(), "user_agents": set(), "motifs": defaultdict(list),
                               "post": [], "premiere": None, "derniere": None})
    for n, l in enumerate(lire("access.log"), 1):
        m = ACCESS.match(l)
        if not m:
            continue
        ip, date, meth, uri, code, _, ua = m.groups()
        d = ips[ip]
        d["requetes"] += 1
        d["codes"][code] += 1
        d["user_agents"].add(ua)
        if not d["outils"] and any(o in ua.lower() for o in OUTILS):
            d["premier_outil"] = {"heure": date, "ua": ua, "preuve": f"access.log:L{n}"}
        d["outils"] |= {o for o in OUTILS if o in ua.lower()}
        # v3 : on décode l'URL avant de chercher les motifs. La v2 cherchait « union select » dans
        # « UNION%20SELECT » et ratait L51-L53, dont la plus grave (lecture de la table users).
        for nom, motif in MOTIFS_WEB.items():
            if re.search(motif, unquote(uri), re.I):
                # v4 : chaque preuve porte son heure (la v3 ne donnait que la 1re heure de l'IP, et le LLM datait
                # tous les événements web de 14:03:00 ; détecté par le contrôle C7)
                d["motifs"][nom].append({"heure": date, "uri": uri, "code": int(code), "ua": ua, "preuve": f"access.log:L{n}"})
        if meth == "POST":
            d["post"].append({"heure": date, "uri": uri, "code": int(code), "ua": ua, "preuve": f"access.log:L{n}"})
        d["premiere"] = d["premiere"] or date
        d["derniere"] = date
    return {ip: {"requetes": d["requetes"], "codes": dict(d["codes"]), "outils_detectes": sorted(d["outils"]),
                 "user_agents": sorted(d["user_agents"]), "motifs": dict(d["motifs"]), "post": d["post"],
                 "premiere": d["premiere"], "derniere": d["derniere"], "premier_outil": d.get("premier_outil"),
                 "suspect": bool(d["outils"] or d["motifs"])} for ip, d in ips.items()}


def dns(seuil_longueur=30):
    clients = defaultdict(lambda: {"requetes": 0, "longues": [], "parents": Counter(), "types": Counter()})
    for n, l in enumerate(lire("dns.log"), 1):
        m = DNS.match(l)
        if not m:
            continue
        date, client, q, t = m.groups()
        d = clients[client]
        d["requetes"] += 1
        d["types"][t] += 1
        label, _, parent = q.partition(".")
        if len(label) >= seuil_longueur:
            d["longues"].append({"heure": date, "longueur": len(label), "entropie": round(entropie(label), 2), "preuve": f"dns.log:L{n}"})
            d["parents"][parent] += 1
    out = {}
    for c, d in clients.items():
        L = d["longues"]
        out[c] = {"requetes": d["requetes"], "types": dict(d["types"]), "requetes_label_long": len(L),
                  "domaines_parents_suspects": dict(d["parents"]),
                  "entropie_moyenne": round(sum(x["entropie"] for x in L) / len(L), 2) if L else None,
                  "premiere": L[0]["heure"] if L else None, "derniere": L[-1]["heure"] if L else None,
                  "preuves": f"{L[0]['preuve']} à {L[-1]['preuve']}" if L else "", "suspect": len(L) >= 10}
    return out


def pretraiter():
    a, actions = auth()
    return {"auth": {"par_ip": a, "actions_privilegiees": actions}, "access": {"par_ip": access()}, "dns": {"par_client": dns()}}


if __name__ == "__main__":
    import json
    print(json.dumps(pretraiter(), ensure_ascii=False, indent=1)[:3000])
