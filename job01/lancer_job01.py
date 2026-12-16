"""Envoie les prompts de l'intro et du Job 01 au LLM et enregistre chaque réponse brute dans reponses/.

Usage : python lancer_job01.py [intro|vague|structure|techniques|tout]
Les réponses sont des données à VÉRIFIER, pas des vérités : le verdict se note dans journal_prompts.md.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "job07"))
from llm_client import ask  # noqa: E402  (client du TP, adapté abonnement Claude)

import prompts  # noqa: E402

SORTIE = Path(__file__).resolve().parent / "reponses"
GROUPES = {"intro": prompts.INTRO, "vague": prompts.VAGUE, "structure": prompts.STRUCTURE,
           "techniques": prompts.TECHNIQUES}


def lancer(nom_groupe, groupe):
    SORTIE.mkdir(exist_ok=True)
    for cle, prompt in groupe.items():
        t0 = time.time()
        reponse = ask([{"role": "user", "content": prompt}])
        duree = time.time() - t0
        fichier = SORTIE / f"{nom_groupe}__{cle}.md"
        fichier.write_text(f"# {nom_groupe} / {cle}\n\n## Prompt\n\n```text\n{prompt}\n```\n\n"
                           f"## Réponse brute du LLM ({duree:.0f} s, {len(reponse.split())} mots)\n\n{reponse}\n",
                           encoding="utf-8")
        print(f"{fichier.name} : {len(reponse.split())} mots, {duree:.0f} s")


if __name__ == "__main__":
    choix = sys.argv[1] if len(sys.argv) > 1 else "tout"
    for nom, groupe in GROUPES.items():
        if choix in ("tout", nom):
            lancer(nom, groupe)
