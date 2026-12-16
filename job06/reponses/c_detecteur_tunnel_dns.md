```python
#!/usr/bin/env python3
"""Détection de tunneling DNS par longueur et entropie du sous-domaine le plus à gauche."""
import argparse
import math
import re
import sys
from collections import Counter, defaultdict

LIGNE = re.compile(
    r"^(?P<ts>\d{2}/\w{3}/\d{4} \d{2}:\d{2}:\d{2}) "
    r"client=(?P<client>\S+) query=(?P<query>\S+) type=(?P<type>\S+)"
)


def entropie(s: str) -> float:
    n = len(s)
    return -sum(c / n * math.log2(c / n) for c in Counter(s).values()) if n else 0.0


def analyser(chemin, seuil_long, seuil_entropie, long_min_entropie):
    stats = defaultdict(lambda: [0, 0.0, 0.0])  # nb suspectes, somme longueurs, somme entropies
    total = ignorees = 0
    with open(chemin, encoding="utf-8", errors="replace") as f:
        for num, ligne in enumerate(f, 1):
            if not ligne.strip():
                continue
            m = LIGNE.match(ligne)
            if not m:
                ignorees += 1
                continue
            total += 1
            nom = m["query"].lower().rstrip(".")
            label, _, parent = nom.partition(".")
            parent = parent or "(racine)"
            longueur, ent = len(label), entropie(label)
            if longueur >= seuil_long or (longueur >= long_min_entropie and ent >= seuil_entropie):
                print(f"[SUSPECT] l.{num} {m['ts']} client={m['client']} type={m['type']} "
                      f"len={longueur} H={ent:.2f} query={nom}")
                s = stats[(m["client"], parent)]
                s[0] += 1
                s[1] += longueur
                s[2] += ent
    return stats, total, ignorees


def main():
    p = argparse.ArgumentParser(description="Détecteur de tunneling DNS (longueur + entropie).")
    p.add_argument("journal", help="chemin du journal DNS")
    p.add_argument("--seuil-longueur", type=int, default=30,
                   help="longueur du label à partir de laquelle une requête est suspecte (défaut 30)")
    p.add_argument("--seuil-entropie", type=float, default=3.5,
                   help="entropie de Shannon (bits/car.) suspecte (défaut 3.5)")
    p.add_argument("--longueur-min-entropie", type=int, default=16,
                   help="longueur minimale pour appliquer le seuil d'entropie (défaut 16)")
    a = p.parse_args()

    try:
        stats, total, ignorees = analyser(a.journal, a.seuil_longueur,
                                          a.seuil_entropie, a.longueur_min_entropie)
    except OSError as e:
        sys.exit(f"Erreur de lecture : {e}")

    print(f"\n== Résumé : {total} requêtes analysées, {ignorees} lignes ignorées ==")
    if not stats:
        print("Aucune requête suspecte.")
        return
    print(f"{'client':<16} {'domaine parent':<40} {'nb':>5} {'long.moy':>9} {'entr.moy':>9}")
    for (client, parent), (nb, sl, se) in sorted(stats.items(), key=lambda kv: -kv[1][0]):
        print(f"{client:<16} {parent:<40} {nb:>5} {sl / nb:>9.1f} {se / nb:>9.2f}")


if __name__ == "__main__":
    main()
```

Une requête est suspecte si son label dépasse `--seuil-longueur` (30), ou si, à partir de `--longueur-min-entropie` (16 caractères), son entropie atteint `--seuil-entropie` (3,5 bits). Cela évite les faux positifs sur les labels courts, dont l'entropie est mécaniquement bornée.
Le « domaine parent » est le nom privé de son label le plus à gauche, faute de liste des suffixes publics dans la bibliothèque standard. Les moyennes du résumé portent uniquement sur les requêtes suspectes.