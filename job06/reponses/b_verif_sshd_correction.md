```python
#!/usr/bin/env python3
"""verif_sshd.py : audit minimal d'un fichier sshd_config. Usage: verif_sshd.py <chemin>"""
import re
import sys
from pathlib import Path


def entier(v):
    try:
        return int(v)
    except ValueError:
        return None


def booleen(v):
    return v in ("yes", "no")


def duree(v):
    # format temps sshd : entier avec suffixe optionnel (s, m, h, d, w), combinable
    return re.fullmatch(r"(\d+[smhdw]?)+", v) is not None


# Directives ignorées par OpenSSH récent : affichées mais non comptées
OBSOLETES = {"Protocol"}

# directive: (défaut OpenSSH, test de conformité, recommandation, test de validité)
REGLES = {
    "PermitRootLogin": ("prohibit-password", lambda v: v == "no",
                        "Définir 'PermitRootLogin no'.",
                        lambda v: v in ("yes", "no", "prohibit-password",
                                        "without-password", "forced-commands-only")),
    "PasswordAuthentication": ("yes", lambda v: v == "no",
                               "Définir 'PasswordAuthentication no' (clés SSH uniquement).",
                               booleen),
    "PermitEmptyPasswords": ("no", lambda v: v == "no",
                             "Définir 'PermitEmptyPasswords no'.",
                             booleen),
    "X11Forwarding": ("no", lambda v: v == "no",
                      "Définir 'X11Forwarding no' si non indispensable.",
                      booleen),
    "MaxAuthTries": ("6", lambda v: entier(v) is not None and 1 <= entier(v) <= 4,
                     "Définir 'MaxAuthTries' entre 1 et 4.",
                     lambda v: entier(v) is not None),
    "Protocol": ("2", lambda v: v == "2",
                 "Définir 'Protocol 2' (ou retirer la directive, SSH-1 est obsolète).",
                 lambda v: True),
    "PubkeyAuthentication": ("yes", lambda v: v == "yes",
                             "Définir 'PubkeyAuthentication yes'.",
                             booleen),
    "ClientAliveInterval": ("0", lambda v: entier(v) is not None and 1 <= entier(v) <= 300,
                            "Définir 'ClientAliveInterval' entre 1 et 300 (0 = désactivé).",
                            duree),
}

LIGNE = re.compile(r"^\s*(\w+)(?:\s*=\s*|\s+)(.+?)\s*$")


def lire_config(chemin):
    """Retourne {directive_minuscule: valeur}. La première occurrence l'emporte (comme sshd).
    Les blocs 'Match' (portée conditionnelle) sont ignorés."""
    valeurs, avertissements = {}, []
    texte = Path(chemin).read_text(encoding="utf-8", errors="replace")
    for ligne in texte.splitlines():
        if not ligne.strip() or ligne.lstrip().startswith("#"):
            continue
        m = LIGNE.match(ligne)
        if not m:
            continue
        cle = m.group(1).lower()
        val = re.sub(r"\s+#.*$", "", m.group(2)).strip().strip('"')
        if cle == "match":
            avertissements.append("Bloc 'Match' rencontré : directives suivantes ignorées.")
            break
        if cle == "include":
            avertissements.append(f"'Include {val}' non suivi : vérifier ces fichiers séparément.")
            continue
        valeurs.setdefault(cle, val)
    return valeurs, avertissements


def main():
    if len(sys.argv) != 2:
        print(f"Usage : {sys.argv[0]} <chemin_sshd_config>", file=sys.stderr)
        return 2
    try:
        valeurs, avert = lire_config(sys.argv[1])
    except OSError as e:
        print(f"Erreur de lecture : {e}", file=sys.stderr)
        return 2

    nb_ko = 0
    print(f"{'Directive':<24}{'Valeur':<22}{'Statut':<34}Recommandation")
    print("-" * 110)
    for nom, (defaut, conforme, reco, valide) in REGLES.items():
        brute = valeurs.get(nom.lower())
        valeur = (brute if brute is not None else defaut).lower()
        affichage = brute if brute is not None else f"{defaut} (défaut)"
        if len(affichage) > 20:
            affichage = affichage[:19] + "…"
        if nom in OBSOLETES:
            statut, reco_aff = "OBSOLÈTE, ignorée", "-"
        elif not valide(valeur):
            statut, reco_aff = "INVALIDE (sshd ne démarrera pas)", reco
            nb_ko += 1
        elif conforme(valeur):
            statut, reco_aff = "OK", "-"
        else:
            statut, reco_aff = "À CORRIGER", reco
            nb_ko += 1
        print(f"{nom:<24}{affichage:<22}{statut:<34}{reco_aff}")

    for a in avert:
        print(f"[!] {a}")
    print(f"\n{nb_ko} point(s) à corriger sur {len(REGLES) - len(OBSOLETES)}.")
    return 1 if nb_ko else 0


if __name__ == "__main__":
    sys.exit(main())
```

- Commentaire en fin de ligne retiré de la valeur ; valeurs invalides (entier, yes/no, durée, `PermitRootLogin`) signalées « INVALIDE (sshd ne démarrera pas) » et comptées.
- `Protocol` affiché « OBSOLÈTE, ignorée », exclu du décompte (dénominateur ajusté) ; valeurs tronquées à 20 caractères et colonne Statut élargie pour garder l'alignement.