"""Teste les règles de détection proposées par le LLM sur les vrais logs du TP.

- Sigma : les règles YAML de regles_llm/ ont été converties en SQL par sigma-cli
  (`sigma convert -t sqlite --without-pipeline regle.yml > regle.sql`, backend pySigma sqlite).
  Ce script charge chaque log dans une table SQLite `logs` et exécute le SQL : on voit quelles lignes déclenchent.
- fail2ban : à lancer à part, `fail2ban-regex ../annexes/logs/auth.log regles_llm/fail2ban_filter_sshd-bf-custom.conf`.
  Ce script simule en plus la jail (maxretry=5, findtime=120 s) pour dire à quelle ligne l'IP aurait été bannie.

Usage : python tester_regles.py
"""
import re
import sqlite3
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
LOGS = ICI.parent / "annexes" / "logs"
REGLES = ICI / "regles_llm"

ACCESS = re.compile(r'^(\S+) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) [^"]*" (\d{3}) (\d+) "[^"]*" "([^"]*)"$')
DNS = re.compile(r"^(\S+ \S+) client=(\S+) query=(\S+) type=(\S+)$")


def base(colonnes, lignes):
    db = sqlite3.connect(":memory:")
    db.create_function("REGEXP", 2, lambda motif, valeur: valeur is not None and re.search(motif, valeur) is not None)
    db.execute("CREATE TABLE logs (ligne INTEGER, " + ", ".join(f"`{c}` TEXT" for c in colonnes) + ")")
    db.executemany(f"INSERT INTO logs VALUES ({', '.join('?' * (len(colonnes) + 1))})", lignes)
    return db


def table_access():
    lignes = []
    for n, l in enumerate((LOGS / "access.log").read_text(encoding="utf-8").splitlines(), 1):
        m = ACCESS.match(l)
        if not m:
            print(f"  access.log L{n} non reconnue")
            continue
        ip, date, methode, uri, code, taille, ua = m.groups()
        stem, _, query = uri.partition("?")
        lignes.append((n, ip, date, methode, stem, query, code, taille, ua))
    return base(["c-ip", "date", "cs-method", "cs-uri-stem", "cs-uri-query", "sc-status", "sc-bytes", "c-useragent"], lignes)


def table_dns():
    lignes = []
    for n, l in enumerate((LOGS / "dns.log").read_text(encoding="utf-8").splitlines(), 1):
        m = DNS.match(l)
        if m:
            lignes.append((n, *m.groups()))
    return base(["date", "client", "query", "type"], lignes)


def plages(nums):
    """[26,27,28,30] -> 'L26-L28, L30'"""
    out, debut = [], None
    for i, n in enumerate(nums):
        if debut is None:
            debut = n
        if i == len(nums) - 1 or nums[i + 1] != n + 1:
            out.append(f"L{debut}" if debut == n else f"L{debut}-L{n}")
            debut = None
    return ", ".join(out) or "aucune"


def tester_sigma():
    tables = {"access": table_access(), "dns": table_dns()}
    for sql in sorted(REGLES.glob("sigma_*.sql")):
        db = tables["dns" if "_dns_" in sql.name else "access"]
        lignes = [r[0] for r in db.execute(sql.read_text(encoding="utf-8").strip())]
        print(f"{sql.stem} : {len(lignes)} ligne(s) déclenchée(s) : {plages(lignes)}")


def simuler_fail2ban(maxretry=5, findtime=120):
    filtre = re.compile(r"sshd\[\d+\]: Failed password for (invalid user )?\S+ from (\S+) port \d+ ssh2")
    echecs = {}
    for n, l in enumerate((LOGS / "auth.log").read_text(encoding="utf-8").splitlines(), 1):
        m = filtre.search(l)
        if not m:
            continue
        t = datetime.strptime("2026 " + l[:15], "%Y %b %d %H:%M:%S")
        ip = m.group(2)
        echecs[ip] = [x for x in echecs.get(ip, []) if (t - x).total_seconds() <= findtime] + [t]
        if len(echecs[ip]) >= maxretry:
            print(f"fail2ban (simulation maxretry={maxretry}, findtime={findtime}s) : {ip} banni à L{n} ({l[7:15]})")
            return


if __name__ == "__main__":
    tester_sigma()
    simuler_fail2ban()
