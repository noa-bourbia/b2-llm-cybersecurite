"""Calcule précision et rappel des IoC extraits par le LLM, par rapport à la liste de référence manuelle.

Précision = IoC corrects / IoC fournis par le LLM ; rappel = IoC corrects / IoC attendus.
Usage : python evaluer.py      (écrit aussi resultats.md)
"""
import json
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
CATEGORIES = ["ipv4", "domaines", "urls", "hashes", "cve", "user_agents"]


def norm(v):
    v = v.strip().lower().replace("hxxp", "http").replace("[.]", ".").replace("[:]", ":")
    v = re.sub(r"^https?://", "", v)
    return re.sub(r"\s+", " ", v).rstrip("/")


def charger_llm(fichier):
    brut = (ICI / "reponses" / fichier).read_text(encoding="utf-8")
    brut = re.sub(r"^```(?:json)?|```$", "", brut.strip(), flags=re.MULTILINE).strip()
    d = json.loads(brut)
    return {c: [x["valeur"] for x in d["iocs"].get(c, [])] for c in CATEGORIES}, d.get("attack", [])


def texte_source(*noms):
    return re.sub(r"\s+", " ", " ".join((ICI / "source" / n).read_text(encoding="utf-8") for n in noms))


def present(valeur, texte):
    # pdftotext coupe parfois une valeur en fin de ligne (« CVE-2021- 21974 ») : on recolle les tirets
    t = texte.lower().replace("hxxp[:]//", "http://").replace("- ", "-")
    return norm(valeur) in norm(t) or valeur.lower() in t


def comparer(llm, ref, texte):
    lignes, tot = [], [0, 0, 0]
    for c in CATEGORIES:
        L, R = {norm(x) for x in llm[c]}, {norm(x) for x in ref.get(c, [])}
        ok = L & R
        tot[0] += len(ok); tot[1] += len(L); tot[2] += len(R)
        p = f"{len(ok)}/{len(L)}" if L else "–"
        r = f"{len(ok)}/{len(R)}" if R else "–"
        fp = [x for x in llm[c] if norm(x) not in R]
        fn = [x for x in ref.get(c, []) if norm(x) not in L]
        inventes = [x for x in fp if not present(x, texte)]
        lignes.append(f"| {c} | {p} | {r} | {', '.join(fp) or '–'} | {', '.join(fn) or '–'} | {', '.join(inventes) or 'aucun'} |")
    entete = ["| Catégorie | Précision | Rappel | En trop (faux positifs) | Manqués | Absents du texte (inventés ou mal recopiés) |",
              "|---|---|---|---|---|---|"]
    total = f"| **Total** | **{tot[0]}/{tot[1]} = {tot[0]/tot[1]:.0%}** | **{tot[0]}/{tot[2]} = {tot[0]/tot[2]:.0%}** | | | |"
    return "\n".join(entete + lignes + [total])


def attack_explicites(attack, texte):
    ids_texte = set(re.findall(r"T1\d{3}(?:\.\d{3})?", texte))
    faux = [a["id"] for a in attack if a.get("explicite_dans_le_texte") and a["id"] not in ids_texte]
    return (f"{len(attack)} techniques proposées, {sum(1 for a in attack if a.get('explicite_dans_le_texte'))} déclarées "
            f"« explicites » ; identifiants ATT&CK présents dans le texte : {len(ids_texte)} ; "
            f"« explicites » à tort : {', '.join(faux) or 'aucune'}")


if __name__ == "__main__":
    ref = json.loads((ICI / "reference_manuelle.json").read_text(encoding="utf-8"))["iocs"]
    out = ["# Résultats (générés par evaluer.py)", ""]

    llm, attack = charger_llm("extraction_section3.json")
    texte = texte_source("houken_section3.txt")
    out += ["## Extraction sur la section 3 (1 674 mots)", "", comparer(llm, ref, texte), "", "ATT&CK : " + attack_explicites(attack, texte), ""]

    # Document long : même référence pour les IoC réseau et fichiers ; pour les CVE, la référence est
    # TOUTES les CVE citées dans les 5 rapports (relevé automatique par expression régulière).
    noms = ["houken_complet.txt"] + [f"long/{p.name}" for p in sorted((ICI / "source" / "long").glob("*.txt"))]
    texte_long = texte_source(*noms)
    ref_long = dict(ref)
    ref_long["cve"] = sorted({re.sub(r"\s", "", c) for c in re.findall(r"CVE-\s?\d{4}-\s?\d{4,7}", texte_long)})
    llm_l, attack_l = charger_llm("extraction_long.json")
    out += [f"## Extraction sur le document long ({len(texte_long.split())} mots, 5 rapports)", "",
            f"Référence CVE : les {len(ref_long['cve'])} CVE citées dans les 5 rapports (relevé automatique).", "",
            comparer(llm_l, ref_long, texte_long), "", "ATT&CK : " + attack_explicites(attack_l, texte_long), ""]

    (ICI / "resultats.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))
