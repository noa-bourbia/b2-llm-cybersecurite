"""Triage automatique d'alertes avec un LLM - squelette du Job 07.
Complétez les zones marquées TODO.
Usage : python triage_alertes.py alertes_exemple.json
"""
import json
import re
import sys

from llm_client import ask

SYSTEM_PROMPT = """TODO : rédigez ici votre prompt système (rôle, contexte, règles, format de sortie).
Le modèle doit répondre UNIQUEMENT par un objet JSON."""

CHAMPS_ATTENDUS = {"severite", "categorie", "technique_mitre", "iocs", "recommandation", "confiance"}
SEVERITES = {"faible", "moyenne", "elevee", "critique"}


def extraire_json(texte):
    """Retire d'éventuelles balises ```json et renvoie un dict, ou None."""
    texte = re.sub(r"^```(?:json)?|```$", "", texte.strip(), flags=re.MULTILINE).strip()
    try:
        return json.loads(texte)
    except json.JSONDecodeError:
        return None


def valider(resultat):
    """Retourne la liste des problèmes détectés (liste vide = OK)."""
    problemes = []
    if resultat is None:
        return ["JSON invalide"]
    manquants = CHAMPS_ATTENDUS - set(resultat)
    if manquants:
        problemes.append(f"champs manquants : {sorted(manquants)}")
    if resultat.get("severite") not in SEVERITES:
        problemes.append("sévérité hors liste autorisée")
    # TODO : ajoutez au moins 2 contrôles (ex. format de la technique MITRE Txxxx, IoC présents dans l'alerte source...)
    return problemes


def trier_alerte(alerte):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": json.dumps(alerte, ensure_ascii=False)},
    ]
    brut = ask(messages)
    resultat = extraire_json(brut)
    return {"alerte": alerte, "reponse_brute": brut, "analyse": resultat, "problemes": valider(resultat)}


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        alertes = json.load(f)
    rapports = [trier_alerte(a) for a in alertes]
    with open("rapport_triage.json", "w", encoding="utf-8") as f:
        json.dump(rapports, f, ensure_ascii=False, indent=2)
    # TODO : générer aussi rapport_triage.md avec une colonne "Validation humaine (OK / corrigé / rejeté)"
    print(f"{len(rapports)} alertes traitées, {sum(1 for r in rapports if r['problemes'])} avec problèmes de validation.")
