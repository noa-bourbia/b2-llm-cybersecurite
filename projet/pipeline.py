"""Pipeline de triage d'incident : pré-traitement (sans LLM) -> analyse LLM -> validation -> rapport.

Usage :
  python pipeline.py                     # tout, avec le modèle par défaut (sonnet)
  LLM_MODEL=haiku python pipeline.py --sortie sortie_haiku
  python pipeline.py --reutiliser        # ne rappelle pas le LLM : régénère validation + rapport
                                         # (par ex. après avoir rempli verification_humaine.json)
Sorties : <sortie>/indicateurs.json, analyse_llm.json, reponses_brutes.json, validation.json, et rapport.md
"""
import argparse
import json
import os
import time
from pathlib import Path

from analyse_llm import analyser
from pretraitement import pretraiter
from rapport import generer
from validation import valider

ICI = Path(__file__).resolve().parent

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--sortie", default="sortie")
    p.add_argument("--reutiliser", action="store_true")
    a = p.parse_args()
    out = ICI / a.sortie
    out.mkdir(exist_ok=True)
    ecrire = lambda nom, d: (out / nom).write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")

    indicateurs = pretraiter()                                   # 1. sans LLM
    ecrire("indicateurs.json", indicateurs)
    if a.reutiliser:
        analyse = json.loads((out / "analyse_llm.json").read_text(encoding="utf-8"))
        meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    else:
        t0 = time.time()
        analyse, bruts = analyser(indicateurs)                   # 2. LLM
        meta = {"modele": os.environ.get("LLM_MODEL") or "sonnet", "essais": len(bruts),
                "duree_s": round(time.time() - t0), "date": time.strftime("%d/%m/%Y %H:%M")}
        ecrire("reponses_brutes.json", bruts)
        ecrire("meta.json", meta)
        if analyse is None:
            raise SystemExit("Échec : pas de JSON valide après 3 essais (voir reponses_brutes.json).")
        ecrire("analyse_llm.json", analyse)
    constats, iocs = valider(analyse, indicateurs)               # 3. validation automatique
    ecrire("validation.json", {"constats": constats, "iocs": iocs})
    vh = ICI / a.sortie / "verification_humaine.json"
    verifs = json.loads(vh.read_text(encoding="utf-8")) if vh.exists() else {}
    rapport = generer(analyse, constats, iocs, meta, verifs)     # 4. rapport
    nom = "rapport.md" if a.sortie == "sortie" else f"rapport_{a.sortie.replace('sortie_', '')}.md"
    (ICI / nom).write_text(rapport, encoding="utf-8")
    ko = sum(c["statut"] != "OK" for c in constats)
    print(f"{len(analyse.get('incidents', []))} incidents, {len(iocs)} IoC, {len(constats)} contrôles dont {ko} en échec -> {nom}")
