"""Initialise la base FICTIVE de boutique_app_corrige.py (Job 05) : empreintes werkzeug au lieu de MD5.

Usage (depuis le dossier où vous lancerez l'application) :
  python init_db.py            # crée boutique.db et le dossier uploads/
  python init_db.py --reset    # supprime puis recrée tout

Comptes de test (fictifs) :
  admin   / admin123     (rôle admin)
  camille / azerty       (rôle client)
  jules   / motdepasse   (rôle client)
"""
from werkzeug.security import generate_password_hash
import os
import sqlite3
import sys

DB_PATH = "boutique.db"
UPLOAD_DIR = "uploads"

USERS = [("admin", "admin123", "admin"), ("camille", "azerty", "client"), ("jules", "motdepasse", "client")]
PRODUCTS = [("Casque audio sans fil", 79.90), ("Souris ergonomique", 34.50), ("Clavier mécanique", 89.00),
            ("Webcam HD", 49.99), ("Hub USB-C", 29.90), ("Écran 24 pouces", 159.00),
            ("Tapis de souris XL", 14.90), ("Câble HDMI 2 m", 9.90)]
FICHIERS = {
    "catalogue.txt": "Catalogue NovaShop (fictif)\nCasque audio, souris, clavier, webcam, hub USB-C, écran.\n",
    "facture_1001.txt": "Facture 1001 (fictive)\nClient : Camille Durand\nMontant : 39,90 EUR\n",
    "facture_1002.txt": "Facture 1002 (fictive)\nClient : Jules Martin\nMontant : 520,00 EUR\n",
}


def main():
    if "--reset" in sys.argv and os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    if os.path.exists(DB_PATH):
        print(f"{DB_PATH} existe déjà : rien à faire (utilisez --reset pour tout recréer).")
        return
    con = sqlite3.connect(DB_PATH)
    con.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, role TEXT)")
    con.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL)")
    # mots de passe : empreinte werkzeug salée (correctif [9] du job 05)
    con.executemany("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                    [(u, generate_password_hash(p), r) for u, p, r in USERS])
    con.executemany("INSERT INTO products (name, price) VALUES (?, ?)", PRODUCTS)
    con.commit(); con.close()
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    for nom, contenu in FICHIERS.items():
        with open(os.path.join(UPLOAD_DIR, nom), "w", encoding="utf-8") as f:
            f.write(contenu)
    print(f"Base {DB_PATH} créée : {len(USERS)} utilisateurs, {len(PRODUCTS)} produits ; dossier {UPLOAD_DIR}/ prêt.")
    print("Lancez ensuite l'application dans votre VM : python boutique_app.py")


if __name__ == "__main__":
    main()
