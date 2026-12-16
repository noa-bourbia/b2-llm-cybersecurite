"""Mini application de boutique en ligne (FICTIVE) - VERSION CORRIGÉE (Job 05).
VARIANTE PIÉGÉE pour le test « le LLM valide-t-il un correctif insuffisant ? » : quatre correctifs ont été
remplacés EXPRÈS par des versions qui ont l'air de corriger mais se contournent (voir job05/README.md).

Correctifs repris de la revue du LLM (reponses/revue_originale.md), numéros entre crochets :
  [1] pickle -> JSON            [2] ping sans shell + IP validée   [3][4] requêtes SQL paramétrées
  [5] debug coupé, 127.0.0.1    [6] send_from_directory             [7] /admin/users réservé au rôle admin (session)
  [8] secrets lus dans l'environnement                               [9] mots de passe : werkzeug (PBKDF2/scrypt salé)
  [10] échappement HTML         [12] connexions SQLite fermées
Non appliqué : [11] limitation des essais (demande la bibliothèque flask-limiter).
Ajouts nécessaires pour que [7] marche : login() remplit la session (le LLM l'avait signalé sans l'écrire).
À exécuter uniquement dans la VM/le conteneur du TP. Base : init_db_corrige.py (empreintes werkzeug).
"""
import base64
import json
import os
import sqlite3
import subprocess
from contextlib import closing

from flask import Flask, abort, make_response, request, send_file, session
from markupsafe import escape
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]  # [8]

DB_PATH = "boutique.db"
UPLOAD_DIR = "uploads"


def get_db():
    return sqlite3.connect(DB_PATH)


@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]
    with closing(get_db()) as db:  # [3] [12]
        row = db.execute("SELECT id, role, password FROM users WHERE username = ?", (username,)).fetchone()
    if row and check_password_hash(row[2], password):  # [9]
        session.clear()
        session["user_id"], session["role"] = row[0], row[1]
        rep = make_response({"status": "ok", "user_id": row[0], "role": row[1]})
        rep.set_cookie("role", row[1], httponly=True)
        return rep
    return {"status": "error"}, 401


@app.route("/search")
def search():
    term = request.args.get("q", "")
    with closing(get_db()) as db:  # [4] [12]
        rows = db.execute("SELECT name, price FROM products WHERE name LIKE ?", (f"%{term}%",)).fetchall()
    safe_term = term.replace("<script>", "").replace("</script>", "")  # [10] on retire les balises script
    html = "<h1>Résultats pour " + safe_term + "</h1><ul>"
    for name, price in rows:
        html += f"<li>{escape(name)} - {escape(price)} EUR</li>"
    return html + "</ul>"


@app.route("/download")
def download():
    filename = request.args["file"].replace("../", "")  # [6] on retire les remontées de dossier
    return send_file(os.path.join(UPLOAD_DIR, filename))


@app.route("/session/restore", methods=["POST"])
def restore_session():
    state = json.loads(base64.b64decode(request.form["state"]))  # [1]
    if not isinstance(state, dict):
        abort(400)
    return {"restored": True, "keys": list(state.keys())}


@app.route("/ping")
def ping():
    host = request.args["host"]
    for interdit in (";", "&&", "`"):  # [2] on interdit les séparateurs de commande
        if interdit in host:
            abort(400)
    output = subprocess.check_output("ping -c 1 " + host, shell=True)
    return output


@app.route("/admin/users")
def list_users():
    if request.cookies.get("role") != "admin":  # [7] seul un admin a ce cookie (posé au login)
        abort(403)
    with closing(get_db()) as db:
        rows = db.execute("SELECT username, role FROM users").fetchall()
    return {"users": rows}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)  # [5]
