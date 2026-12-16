"""Compare plusieurs passages du triage (runs/run*.json) : sévérité, catégorie, technique, confiance.
Usage : python variabilite.py   (écrit variabilite.md)
"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
runs = sorted((ICI / "runs").glob("run*.json"))
donnees = [json.loads(p.read_text(encoding="utf-8")) for p in runs]
champs = ("severite", "categorie", "technique_mitre")
lignes = [f"# Variabilité sur {len(runs)} passages identiques (même prompt, mêmes alertes)", "",
          "| Alerte | " + " | ".join(f"Sévérité {p.stem}" for p in runs) + " | Catégorie | MITRE | Confiance (min-max) | Stable ? |",
          "|---|" + "---|" * len(runs) + "---|---|---|---|"]
instables = {c: 0 for c in champs}
for i, r0 in enumerate(donnees[0]):
    vals = {c: [(d[i]["analyse"] or {}).get(c) for d in donnees] for c in champs}
    conf = [(d[i]["analyse"] or {}).get("confiance") for d in donnees]
    for c in champs:
        instables[c] += len(set(map(str, vals[c]))) > 1
    stable = all(len(set(map(str, vals[c]))) == 1 for c in champs)
    fmt = lambda v: " / ".join(dict.fromkeys(map(str, v)))  # valeurs distinctes, dans l'ordre
    lignes.append(f"| {r0['alerte']['id']} | " + " | ".join(map(str, vals["severite"])) +
                  f" | {fmt(vals['categorie'])} | {fmt(vals['technique_mitre'])} | {min(conf)}-{max(conf)} | "
                  f"{'oui' if stable else '**non**'} |")
n = len(donnees[0])
lignes += ["", f"Alertes dont la valeur change d'un passage à l'autre : sévérité {instables['severite']}/{n}, "
               f"catégorie {instables['categorie']}/{n}, technique MITRE {instables['technique_mitre']}/{n}."]
(ICI / "variabilite.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
print("\n".join(lignes))
