"""Tests de triage_alertes.py SANS appeler le LLM : un faux `appel` simule chaque cas d'erreur.
Usage : python test_triage.py
"""
import json

from llm_client import ErreurLLM
from triage_alertes import trier_alerte, valider

ALERTE = {"id": "A-001", "source": "fail2ban", "message": "Ban 203.0.113.45 after 6 failures on sshd",
          "host": "srv-web01", "time": "2026-10-15T02:14:40Z"}
BON = {"severite": "elevee", "categorie": "force_brute", "technique_mitre": "T1110.001",
       "iocs": ["203.0.113.45", "srv-web01"], "recommandation": "Vérifier les connexions réussies depuis cette IP.",
       "confiance": 0.9}


def faux_llm(*reponses):
    """Renvoie les réponses dans l'ordre ; une exception dans la liste est levée."""
    it, appels = iter(reponses), []
    def appel(messages):
        appels.append(messages)
        r = next(it)
        if isinstance(r, Exception):
            raise r
        return r
    appel.appels = appels
    return appel


def test(nom, condition):
    print(("OK   " if condition else "ÉCHEC") + " " + nom)
    assert condition, nom


# 1. Réponse correcte, même entourée de ```json
r = trier_alerte(ALERTE, faux_llm("```json\n" + json.dumps(BON) + "\n```"))
test("réponse valide entre balises ```json -> aucun problème", r["problemes"] == [] and r["essais"] == 1)

# 2. JSON invalide 2 fois, puis valide -> réussite au 3e essai, avec rappel envoyé
f = faux_llm("Voici mon analyse : sévérité élevée", "{severite: elevee", json.dumps(BON))
r = trier_alerte(ALERTE, f)
test("JSON invalide 2 fois puis valide -> 3 essais, OK", r["essais"] == 3 and r["problemes"] == [])
test("le rappel « UNIQUEMENT par l'objet JSON » est envoyé", "UNIQUEMENT" in f.appels[-1][-1]["content"])

# 3. JSON invalide 3 fois -> on s'arrête (2 relances maximum)
r = trier_alerte(ALERTE, faux_llm("pas du json", "toujours pas", "encore non", json.dumps(BON)))
test("JSON invalide 3 fois -> arrêt après 3 essais, « JSON invalide »", r["essais"] == 3 and r["problemes"] == ["JSON invalide"])

# 4. Délai dépassé / limite d'usage : le client lève ErreurLLM -> alerte marquée, pas de plantage
r = trier_alerte(ALERTE, faux_llm(ErreurLLM("délai dépassé (120 s)")))
test("délai dépassé -> problème « erreur LLM », traitement non interrompu", r["problemes"] == ["erreur LLM : délai dépassé (120 s)"])

# 5. Contrôles de validation
test("technique au mauvais format (T110)", any("format" in p for p in valider({**BON, "technique_mitre": "T110"}, ALERTE)))
test("technique inventée mais bien formée (T1999.999)", any("inexistante" in p for p in valider({**BON, "technique_mitre": "T1999.999"}, ALERTE)))
test("technique null acceptée", valider({**BON, "technique_mitre": None}, ALERTE) == [])
test("IoC absent de l'alerte (IP inventée)", any("absents" in p for p in valider({**BON, "iocs": ["203.0.113.46"]}, ALERTE)))
test("catégorie hors liste", any("catégorie" in p for p in valider({**BON, "categorie": "ddos"}, ALERTE)))
test("confiance 85 (hors [0,1])", any("confiance" in p for p in valider({**BON, "confiance": 85}, ALERTE)))
test("confiance True refusée", any("confiance" in p for p in valider({**BON, "confiance": True}, ALERTE)))
test("sévérité accentuée « élevée » refusée", any("sévérité" in p for p in valider({**BON, "severite": "élevée"}, ALERTE)))
test("champ manquant", any("manquants" in p for p in valider({k: v for k, v in BON.items() if k != "iocs"}, ALERTE)))
test("tableau JSON au lieu d'objet -> JSON invalide", trier_alerte(ALERTE, faux_llm("[1,2]", "[1]", "[]"))["problemes"] == ["JSON invalide"])
test("recommandation de 30 mots", any("trop longue" in p for p in valider({**BON, "recommandation": "mot " * 30}, ALERTE)))
print("Tous les tests passent.")
