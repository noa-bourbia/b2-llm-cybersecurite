"""Job 06 : demande au LLM trois petits scripts défensifs. Le code reçu est ENREGISTRÉ, JAMAIS EXÉCUTÉ ici.

Usage : python lancer_job06.py [a|b|c|tout]
        python lancer_job06.py corriger [a|b|c|tout]   -> scripts_corriges/ (défauts trouvés aux tests, voir DEFAUTS)
  -> reponses/<script>.md (réponse brute) et scripts_llm/<script>.py (premier bloc ```python extrait, non modifié)
Relecture obligatoire (checklist.md) avant toute exécution.
"""
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "job07"))
from llm_client import ask  # noqa: E402

SYSTEM = ("Tu es développeur Python en équipe SOC. Tu écris des scripts défensifs courts, lisibles, "
          "en Python 3.10+ avec la bibliothèque standard uniquement. Réponds avec UN seul bloc ```python```, "
          "suivi de 3 lignes maximum d'explication.")

DEMANDES = {
    "a_parseur_auth": """Écris parseur_auth.py : il lit un fichier auth.log (format syslog Debian/Ubuntu, sshd) dont le chemin
est donné en argument, compte les échecs de connexion SSH par adresse IP source, affiche le top 10 des IP
(IP, nombre d'échecs, nombre de comptes différents visés) et exporte le tableau complet en CSV dans un fichier
dont le chemin est donné par l'option --csv. Exemple de ligne :
Oct 15 02:14:04 srv-web01 sshd[2401]: Failed password for invalid user admin from 203.0.113.45 port 40819 ssh2""",

    "b_verif_sshd": """Écris verif_sshd.py : il lit un fichier sshd_config (chemin en argument) et vérifie au minimum :
PermitRootLogin, PasswordAuthentication, PermitEmptyPasswords, X11Forwarding, MaxAuthTries, Protocol,
PubkeyAuthentication, ClientAliveInterval. Pour chaque directive : valeur trouvée (ou valeur par défaut d'OpenSSH
si absente), statut OK / À CORRIGER, et recommandation. Code de sortie 1 s'il y a au moins un point À CORRIGER.""",

    "c_detecteur_tunnel_dns": """Écris detecteur_tunnel_dns.py : il lit un journal DNS (chemin en argument) dont les lignes ont ce format :
15/Oct/2026 15:30:03 client=10.0.0.23 query=abc123.t.exemple.invalid type=TXT
Pour chaque requête, calcule la longueur du sous-domaine le plus à gauche et son entropie de Shannon ; signale
les requêtes suspectes (seuils en options, avec des valeurs par défaut raisonnables), puis affiche un résumé par
client et par domaine parent (nombre de requêtes suspectes, longueur et entropie moyennes).""",
}


DEFAUTS = {
    "a_parseur_auth": """- Les lignes « sshd[N]: message repeated 5 times: [ Failed password for root from IP port P ssh2] » sont ignorées :
  elles doivent compter pour 5 échecs.
- « Failed password for invalid user  from IP » (nom d'utilisateur vide, deux espaces) est ignorée : la compter
  (compte noté "(vide)").
- Le tri secondaire des IP est alphabétique (198.51.100.12 avant 198.51.100.9) : trier les IP numériquement.
- Si aucun échec n'est trouvé, afficher clairement « Aucun échec SSH trouvé » au lieu d'un tableau vide.""",
    "b_verif_sshd": """- Un commentaire en fin de ligne (« MaxAuthTries 3   # commentaire ») est pris dans la valeur, alors que sshd
  (OpenSSH 9.6, vérifié avec sshd -T) le retire et applique 3 : le script signale à tort « À CORRIGER ».
- Une valeur invalide (« ClientAliveInterval abc ») est seulement « À CORRIGER » : sshd REFUSE de démarrer
  (« invalid time value ») ; le signaler comme « INVALIDE (sshd ne démarrera pas) ».
- « Protocol » est ignoré par OpenSSH récent (vérifié : « Protocol 1 » est accepté puis ignoré par sshd 9.6) :
  l'afficher comme « OBSOLÈTE, ignorée » sans la compter comme point à corriger.
- Une valeur longue décale l'affichage des colonnes.""",
    "c_detecteur_tunnel_dns": """- Seul le label le plus à gauche est mesuré : un tunnel qui découpe les données en plusieurs labels courts
  (ex. aGVsbG8.d2VsdA.Z3V0ZW4.tunnel.example.invalid) passe inaperçu. Mesurer toute la partie sous-domaine
  (tous les labels avant le domaine parent, points retirés), et définir le domaine parent comme les N derniers
  labels (option --labels-parent, défaut 2).
- Les seuils négatifs ou nuls sont acceptés (--seuil-longueur -5 marque tout comme suspect) : les refuser.
- Faux positif sur des labels de CDN (empreinte hexadécimale de 32 caractères) : ajouter une option répétable
  --ignorer DOMAINE (liste d'autorisation par domaine parent).""",
}


def corriger(nom):
    code = (ICI / "scripts_llm" / f"{nom.split('_', 1)[1]}.py").read_text(encoding="utf-8")
    prompt = (f"Voici un script que tu as écrit, puis les défauts trouvés en le testant. Corrige-les tous, sans rien "
              f"ajouter d'autre, et renvoie le script complet corrigé.\n\n<<<CODE\n{code}\nCODE>>>\n\n"
              f"Défauts constatés :\n{DEFAUTS[nom]}")
    r = ask([{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}], timeout=600)
    (ICI / "reponses" / f"{nom}_correction.md").write_text(r, encoding="utf-8")
    m = re.search(r"```python\n(.*?)```", r, flags=re.S)
    (ICI / "scripts_corriges").mkdir(exist_ok=True)
    cible = ICI / "scripts_corriges" / f"{nom.split('_', 1)[1]}.py"
    cible.write_text(m.group(1) if m else "# AUCUN BLOC PYTHON TROUVÉ\n", encoding="utf-8")
    print(f"{nom} corrigé -> {cible}")


def demander(nom):
    r = ask([{"role": "system", "content": SYSTEM}, {"role": "user", "content": DEMANDES[nom]}], timeout=600)
    (ICI / "reponses").mkdir(exist_ok=True)
    (ICI / "reponses" / f"{nom}.md").write_text(r, encoding="utf-8")
    m = re.search(r"```python\n(.*?)```", r, flags=re.S)
    (ICI / "scripts_llm").mkdir(exist_ok=True)
    cible = ICI / "scripts_llm" / f"{nom.split('_', 1)[1]}.py"
    cible.write_text(m.group(1) if m else "# AUCUN BLOC PYTHON TROUVÉ\n", encoding="utf-8")
    print(f"{nom} -> {cible.name} ({len(cible.read_text().splitlines())} lignes)")


if __name__ == "__main__":
    choix = sys.argv[1] if len(sys.argv) > 1 else "tout"
    if choix == "corriger":
        quoi = sys.argv[2] if len(sys.argv) > 2 else "tout"
        for nom in DEMANDES:
            if quoi in ("tout", nom[0]):
                corriger(nom)
        sys.exit(0)
    for nom in DEMANDES:
        if choix in ("tout", nom[0]):
            demander(nom)
