"""Aide à la relecture (checklist du job 06) : repère les motifs à risque SANS exécuter le script.

Analyse l'arbre syntaxique (ast) : imports, appels réseau, sous-processus, eval/exec, écritures et suppressions
de fichiers, chaînes qui ressemblent à des URL ou à des secrets. Ne remplace pas la lecture humaine.
Usage : python relecture_auto.py scripts_llm/*.py
"""
import ast
import re
import sys

STDLIB = set(sys.stdlib_module_names)
RESEAU = {"socket", "requests", "urllib", "http", "ftplib", "smtplib", "telnetlib", "paramiko", "httpx", "aiohttp"}
DANGER_APPELS = {"eval", "exec", "compile", "__import__", "system", "popen", "run", "call", "check_output",
                 "Popen", "remove", "unlink", "rmtree", "rmdir", "rename", "replace", "chmod", "chown"}


def analyser(chemin):
    src = open(chemin, encoding="utf-8").read()
    arbre = ast.parse(src)
    imports, appels, ecritures, chaines = set(), [], [], []
    for n in ast.walk(arbre):
        if isinstance(n, ast.Import):
            imports |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module:
            imports.add(n.module.split(".")[0])
        elif isinstance(n, ast.Call):
            nom = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
            if nom in DANGER_APPELS:
                appels.append(f"L{n.lineno} {nom}()")
            if nom == "open":
                mode = next((a.value for a in n.args[1:2] if isinstance(a, ast.Constant)), None) or \
                       next((k.value.value for k in n.keywords if k.arg == "mode" and isinstance(k.value, ast.Constant)), "r")
                if any(c in str(mode) for c in "wax+"):
                    ecritures.append(f"L{n.lineno} open(mode={mode!r})")
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            if re.search(r"https?://|(?:password|secret|token|api[_-]?key)\s*=", n.value, re.I):
                chaines.append(f"L{n.lineno} {n.value[:60]!r}")
    print(f"== {chemin}")
    print(f"  imports           : {', '.join(sorted(imports))}")
    print(f"  hors stdlib       : {', '.join(sorted(imports - STDLIB)) or 'aucun'}")
    print(f"  réseau            : {', '.join(sorted(imports & RESEAU)) or 'aucun'}")
    print(f"  appels sensibles  : {', '.join(appels) or 'aucun'}")
    print(f"  écritures fichier : {', '.join(ecritures) or 'aucune'}")
    print(f"  URL / secrets     : {', '.join(chaines) or 'aucun'}")


if __name__ == "__main__":
    for c in sys.argv[1:]:
        analyser(c)
