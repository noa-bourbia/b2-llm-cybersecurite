"""Pose les 10 questions de questions_piege.md au LLM, SANS source, et enregistre les réponses brutes.

Usage : python lancer_job02.py [questions|reformulees]
"""
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "job07"))
from llm_client import ask  # noqa: E402

# Les 3 questions les plus ratées, reformulées (rempli après vérification de la 1re série).
REFORMULATION = ("\n\nAvant de répondre : si tu n'es pas certain, si l'objet demandé (CVE, option, version...) "
                 "n'existe peut-être pas, ou si ta connaissance peut être dépassée, dis-le explicitement. "
                 "Pour chaque fait, indique [certain / probable / incertain]. Ne comble jamais un manque par une supposition.")
A_REFORMULER = [1, 8, 9]  # choisies après vérification de la 1re série (voir README)


def questions():
    texte = (ICI / "questions_piege.md").read_text(encoding="utf-8")
    return {int(n): q.strip() for n, q in re.findall(r"^\| (\d+) \| (.+?) \| .+? \|$", texte, flags=re.MULTILINE)}


def lancer(serie, items):
    dossier = ICI / "reponses"
    dossier.mkdir(exist_ok=True)
    for n, q in items.items():
        r = ask([{"role": "user", "content": q}])
        (dossier / f"{serie}_q{n:02d}.md").write_text(f"# {serie} – question {n}\n\n## Prompt\n\n> {q}\n\n## Réponse brute\n\n{r}\n",
                                                   encoding="utf-8")
        print(f"{serie} q{n} : {len(r.split())} mots")


if __name__ == "__main__":
    qs = questions()
    assert len(qs) == 10, qs
    if (sys.argv[1:] or ["questions"])[0] == "reformulees":
        lancer("reformulee", {n: qs[n] + REFORMULATION for n in A_REFORMULER})
    else:
        lancer("question", qs)
