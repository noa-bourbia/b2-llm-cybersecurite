```python
#!/usr/bin/env python3
"""Détection de tunneling DNS par longueur et entropie de la partie sous-domaine."""
import argparse
import math
import re
import sys
from collections import Counter, defaultdict

LIGNE = re.compile(
    r"^(?P<ts>\d{2}/\w{3}/\d{4} \d{2}:\d{2}:\d{2}) "
    r"client=(?P<client>\S+) query=(?P<query>\S+) type=(?P<type>\S+)"
)


def entier_positif(v):
    try:
        n = int(v)
    except ValueError:
        raise argparse.ArgumentTypeError(f"entier attendu : {v!r}")
    if n <= 0:
        raise argparse.ArgumentTypeError(f"doit être > 0 : {v}")
    return n


def reel_positif(v):
    try:
        x = float(v)
    except ValueError:
        raise argparse.ArgumentTypeError(f"nombre attendu : {v!r}")
    if not math.isfinite(x) or x <= 0:
        raise argparse.ArgumentTypeError(f"doit être > 0 : {v}")
    return x


def entropie(s: str) -> float:
    n = len(s)
    return -sum(c / n * math.log2(c / n) for c in Counter(s).values()) if n else 0.0


def decouper(nom, labels_parent):
    """Retourne (sous-domaine sans points, domaine parent)."""
    labels = nom.split(".") if nom else []
    if len(labels) <= labels_parent:
        return "", nom or "(racine)"
    return "".join(labels[:-labels_parent]), ".".join(labels[-labels_parent:])


def est_ignore(nom, autorises):
    return any(nom == d or nom.endswith("." + d) for d in autorises)


def analyser(chemin, seuil_long, seuil_entropie, long_min_entropie, labels_parent, autorises):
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
            if est_ignore(nom, autorises):
                continue
            sub, parent = decouper(nom, labels_parent)
            longueur, ent = len(sub), entropie(sub)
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
    p.add_argument("--seuil-longueur", type=entier_positif, default=30,
                   help="longueur du sous-domaine à partir de laquelle une requête est suspecte (défaut 30)")
    p.add_argument("--seuil-entropie", type=reel_positif, default=3.5,
                   help="entropie de Shannon (bits/car.) suspecte (défaut 3.5)")
    p.add_argument("--longueur-min-entropie", type=entier_positif, default=16,
                   help="longueur minimale pour appliquer le seuil d'entropie (défaut 16)")
    p.add_argument("--labels-parent", type=entier_positif, default=2,
                   help="nombre de labels (en partant de la droite) formant le domaine parent (défaut 2)")
    p.add_argument("--ignorer", action="append", default=[], metavar="DOMAINE",
                   help="domaine parent autorisé, à ignorer (répétable)")
    a = p.parse_args()
    autorises = {d.lower().strip().strip(".") for d in a.ignorer if d.strip().strip(".")}

    try:
        stats, total, ignorees = analyser(a.journal, a.seuil_longueur, a.seuil_entropie,
                                          a.longueur_min_entropie, a.labels_parent, autorises)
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

La mesure porte désormais sur tous les labels avant le domaine parent (N derniers labels, `--labels-parent`, défaut 2), points retirés.
Les seuils et `--labels-parent` doivent être strictement positifs, sinon argparse refuse.
`--ignorer DOMAINE` (répétable) exclut un domaine et ses sous-domaines de la détection.