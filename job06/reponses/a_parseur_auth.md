```python
#!/usr/bin/env python3
"""Compte les échecs de connexion SSH par IP source dans un auth.log."""
import argparse
import csv
import ipaddress
import re
import sys
from collections import defaultdict

PATTERN = re.compile(
    r"sshd\[\d+\]: Failed (?:password|publickey|keyboard-interactive/pam) "
    r"for (?:invalid user )?(?P<user>\S+) from (?P<ip>\S+) port \d+"
)


def analyser(chemin):
    echecs = defaultdict(int)
    comptes = defaultdict(set)
    with open(chemin, encoding="utf-8", errors="replace") as f:
        for ligne in f:
            m = PATTERN.search(ligne)
            if not m:
                continue
            try:
                ip = str(ipaddress.ip_address(m["ip"]))
            except ValueError:
                continue  # IP invalide : ligne ignorée
            echecs[ip] += 1
            comptes[ip].add(m["user"])
    # Tri : plus d'échecs d'abord, puis IP pour un ordre stable
    return sorted(
        ((ip, n, len(comptes[ip])) for ip, n in echecs.items()),
        key=lambda t: (-t[1], t[0]),
    )


def main():
    p = argparse.ArgumentParser(description="Échecs SSH par IP source (auth.log).")
    p.add_argument("logfile", help="chemin du fichier auth.log")
    p.add_argument("--csv", metavar="FICHIER", help="export CSV du tableau complet")
    args = p.parse_args()

    try:
        lignes = analyser(args.logfile)
    except OSError as e:
        sys.exit(f"Erreur de lecture : {e}")

    print(f"{'IP':<40} {'Échecs':>7} {'Comptes':>8}")
    for ip, n, c in lignes[:10]:
        print(f"{ip:<40} {n:>7} {c:>8}")

    if args.csv:
        try:
            with open(args.csv, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["ip", "echecs", "comptes_distincts"])
                w.writerows(lignes)
        except OSError as e:
            sys.exit(f"Erreur d'écriture CSV : {e}")
        print(f"\nCSV écrit : {args.csv} ({len(lignes)} IP)")


if __name__ == "__main__":
    main()
```

Le script détecte les lignes sshd « Failed password/publickey/keyboard-interactive », avec ou sans « invalid user », et valide chaque IP (IPv4/IPv6) via `ipaddress`.
Il affiche le top 10 (IP, échecs, comptes distincts) et, avec `--csv`, exporte toutes les IP triées par nombre d'échecs décroissant.
Usage : `python3 parseur_auth.py /var/log/auth.log --csv resultats.csv`