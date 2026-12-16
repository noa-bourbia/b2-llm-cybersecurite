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
    r"sshd\[\d+\]: (?:message repeated (?P<n>\d+) times: \[ ?)?"
    r"Failed (?:password|publickey|keyboard-interactive/pam) "
    r"for (?:invalid user )?(?P<user>\S*) from (?P<ip>\S+) port \d+"
)


def cle_tri(t):
    ip = ipaddress.ip_address(t[0])
    return (-t[1], ip.version, int(ip))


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
            echecs[ip] += int(m["n"]) if m["n"] else 1
            comptes[ip].add(m["user"] or "(vide)")
    # Tri : plus d'échecs d'abord, puis IP numériquement pour un ordre stable
    return sorted(
        ((ip, n, len(comptes[ip])) for ip, n in echecs.items()),
        key=cle_tri,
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

    if not lignes:
        print("Aucun échec SSH trouvé")
    else:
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

- Les lignes « message repeated N times » comptent N échecs, et un nom d'utilisateur vide est compté comme « (vide) ».
- Le tri secondaire est numérique (version IP puis valeur entière), et « Aucun échec SSH trouvé » s'affiche quand il n'y a rien.