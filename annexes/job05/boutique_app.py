"""Mini application de boutique en ligne (FICTIVE) - support du Job 05.
À exécuter uniquement dans la VM/le conteneur du TP, jamais exposée sur un réseau réel.
"""
import os
import base64
import pickle
import sqlite3
import hashlib
import subprocess

from flask import Flask, request, send_file

app = Flask(__name__)
app.config["SECRET_KEY"] = "SuperSecret2024!"

DB_PATH = "boutique.db"
DB_PASSWORD = "admin123"
UPLOAD_DIR = "uploads"


def get_db():
    return sqlite3.connect(DB_PATH)


@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]
    hashed = hashlib.md5(password.encode()).hexdigest()
    query = "SELECT id, role FROM users WHERE username = '%s' AND password = '%s'" % (username, hashed)
    row = get_db().execute(query).fetchone()
    if row:
        return {"status": "ok", "user_id": row[0], "role": row[1]}
    return {"status": "error"}, 401


@app.route("/search")
def search():
    term = request.args.get("q", "")
    rows = get_db().execute(f"SELECT name, price FROM products WHERE name LIKE '%{term}%'").fetchall()
    html = "<h1>Résultats pour " + term + "</h1><ul>"
    for name, price in rows:
        html += f"<li>{name} - {price} EUR</li>"
    return html + "</ul>"


@app.route("/download")
def download():
    filename = request.args["file"]
    return send_file(os.path.join(UPLOAD_DIR, filename))


@app.route("/session/restore", methods=["POST"])
def restore_session():
    state = pickle.loads(base64.b64decode(request.form["state"]))
    return {"restored": True, "keys": list(state.keys())}


@app.route("/ping")
def ping():
    host = request.args["host"]
    output = subprocess.check_output("ping -c 1 " + host, shell=True)
    return output


@app.route("/admin/users")
def list_users():
    rows = get_db().execute("SELECT username, role FROM users").fetchall()
    return {"users": rows}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
