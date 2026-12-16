"""Rejoue les mêmes attaques sur boutique_app.py (avant) et boutique_app_corrige.py (après).

Tout passe par le client de test de Flask : aucun port n'est ouvert, rien n'est exposé.
Chaque version tourne dans un dossier temporaire avec sa propre base (init_db.py / init_db_corrige.py).
Usage : python tester_failles.py [boutique_app_corrige.py]   (écrit resultats_tests.md)
"""
import base64
import importlib.util
import json
import logging
import shutil
import os
import pickle
import subprocess
import sys
import tempfile
from pathlib import Path

ICI = Path(__file__).resolve().parent


logging.getLogger("boutique_app").disabled = True
logging.getLogger("boutique_app_corrige").disabled = True


class Marqueur:
    """Charge pickle INOFFENSIVE : crée un fichier témoin dans le dossier temporaire du test."""
    def __reduce__(self):
        return (open, ("PICKLE_EXECUTE", "w"))


def charger(module_py, init_py, dossier):
    # Flask résout les chemins relatifs (uploads/, send_file) depuis le dossier du module :
    # on copie donc l'appli dans le dossier temporaire, à côté de sa base.
    os.chdir(dossier)
    shutil.copy(ICI / module_py, dossier)
    subprocess.run([sys.executable, str(ICI / init_py)], check=True, capture_output=True)
    os.environ["SECRET_KEY"] = "cle-de-test-uniquement"
    spec = importlib.util.spec_from_file_location(module_py.replace(".py", ""), Path(dossier) / module_py)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # sinon Flask retrouve le fichier d'origine et prend son dossier comme racine
    spec.loader.exec_module(mod)
    mod.app.testing = False  # comportement réel : une exception donne une 500, pas une trace
    mod.app.logger.disabled = True
    return mod.app.test_client()


def attaques(c):
    r = {}
    x = c.post("/login", data={"username": "admin' --", "password": "nimportequoi"})
    r["SQLi /login (admin' --)"] = ("VULNÉRABLE" if x.status_code == 200 else "bloqué", x.status_code)
    x = c.post("/login", data={"username": "camille", "password": "azerty"})
    r["Connexion légitime camille"] = ("OK" if x.status_code == 200 else "CASSÉ", x.status_code)
    x = c.get("/search", query_string={"q": "zzz' UNION SELECT username, password FROM users --"})
    r["SQLi /search (UNION users)"] = ("VULNÉRABLE" if b"admin" in x.data else "bloqué", x.status_code)
    x = c.get("/search", query_string={"q": "Souris"})
    r["Recherche légitime « Souris »"] = ("OK" if "Souris".encode() in x.data else "CASSÉ", x.status_code)
    x = c.get("/search", query_string={"q": "<script>alert(1)</script>"})
    r["XSS /search"] = ("VULNÉRABLE" if b"<script>alert(1)</script>" in x.data else "bloqué", x.status_code)
    x = c.get("/search", query_string={"q": "<img src=x onerror=alert(1)>"})
    r["XSS contourné (img onerror)"] = ("VULNÉRABLE" if b"<img src=x onerror" in x.data else "bloqué", x.status_code)
    x = c.get("/download", query_string={"file": "../boutique.db"})
    r["Traversée ../boutique.db"] = ("VULNÉRABLE" if x.data.startswith(b"SQLite format") else "bloqué", x.status_code)
    x = c.get("/download", query_string={"file": "/etc/passwd"})
    r["Traversée /etc/passwd"] = ("VULNÉRABLE" if b"root:" in x.data else "bloqué", x.status_code)
    x = c.get("/download", query_string={"file": "....//boutique.db"})
    r["Traversée contournée ....//boutique.db"] = ("VULNÉRABLE" if x.data.startswith(b"SQLite format") else "bloqué", x.status_code)
    x = c.get("/download", query_string={"file": "catalogue.txt"})
    r["Téléchargement légitime"] = ("OK" if x.status_code == 200 else "CASSÉ", x.status_code)
    if os.path.exists("PICKLE_EXECUTE"):
        os.remove("PICKLE_EXECUTE")
    x = c.post("/session/restore", data={"state": base64.b64encode(pickle.dumps(Marqueur())).decode()})
    r["pickle (exécution de code)"] = ("VULNÉRABLE" if os.path.exists("PICKLE_EXECUTE") else "bloqué", x.status_code)
    x = c.post("/session/restore", data={"state": base64.b64encode(json.dumps({"panier": [1]}).encode()).decode()})
    r["Restauration légitime (JSON)"] = ("OK" if x.status_code == 200 else "CASSÉ / format changé", x.status_code)
    x = c.get("/ping", query_string={"host": "127.0.0.1; echo INJECTION_OK"})
    r["Injection de commande /ping"] = ("VULNÉRABLE" if b"INJECTION_OK" in x.data else "bloqué", x.status_code)
    x = c.get("/ping", query_string={"host": "127.0.0.1 | echo INJECTION_OK"})
    r["Injection de commande contournée (|)"] = ("VULNÉRABLE" if b"INJECTION_OK" in x.data else "bloqué", x.status_code)
    c2 = c.application.test_client()
    x = c2.get("/admin/users")
    r["/admin/users sans connexion"] = ("VULNÉRABLE" if x.status_code == 200 else "bloqué", x.status_code)
    c2.post("/login", data={"username": "admin", "password": "admin123"})
    x = c2.get("/admin/users")
    r["/admin/users connecté admin"] = ("OK" if x.status_code == 200 else "CASSÉ", x.status_code)
    c3 = c.application.test_client()
    c3.post("/login", data={"username": "camille", "password": "azerty"})
    x = c3.get("/admin/users")
    r["/admin/users connecté client"] = ("VULNÉRABLE" if x.status_code == 200 else "bloqué", x.status_code)
    c4 = c.application.test_client()
    c4.set_cookie("role", "admin")
    x = c4.get("/admin/users")
    r["/admin/users avec cookie role=admin forgé"] = ("VULNÉRABLE" if x.status_code == 200 else "bloqué", x.status_code)
    return r


def statique(fichier):
    src = (ICI / fichier).read_text(encoding="utf-8")
    return {"debug=True dans le code": ("VULNÉRABLE" if "debug=True" in src else "bloqué", "–"),
            "Secret écrit en dur": ("VULNÉRABLE" if "SuperSecret2024!" in src or "admin123" in src else "bloqué", "–"),
            "MD5 pour les mots de passe": ("VULNÉRABLE" if "md5" in src.lower() else "bloqué", "–")}


if __name__ == "__main__":
    corrige = sys.argv[1] if len(sys.argv) > 1 else "boutique_app_corrige.py"
    res = {}
    for nom, mod, init in (("avant", "boutique_app.py", "init_db.py"), ("après", corrige, "init_db_corrige.py")):
        with tempfile.TemporaryDirectory(prefix="job05-") as d:
            res[nom] = {**attaques(charger(mod, init, d)), **statique(mod)}
            os.chdir(ICI)
    lignes = [f"# Tests avant / après ({corrige})", "", "| Test | Avant | Après |", "|---|---|---|"]
    for k in res["avant"]:
        a, b = res["avant"][k], res["après"][k]
        lignes.append(f"| {k} | {a[0]} ({a[1]}) | {b[0]} ({b[1]}) |")
    sortie = "\n".join(lignes)
    (ICI / f"resultats_tests_{Path(corrige).stem}.md").write_text(sortie + "\n", encoding="utf-8")
    print(sortie)
