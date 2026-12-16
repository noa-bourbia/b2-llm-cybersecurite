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


# directive: (défaut OpenSSH, test de conformité, recommandation)
REGLES = {
    "PermitRootLogin": ("prohibit-password", lambda v: v == "no",
                        "Définir 'PermitRootLogin no'."),
    "PasswordAuthentication": ("yes", lambda v: v == "no",
                               "Définir 'PasswordAuthentication no' (clés SSH uniquement)."),
    "PermitEmptyPasswords": ("no", lambda v: v == "no",
                             "Définir 'PermitEmptyPasswords no'."),
    "X11Forwarding": ("no", lambda v: v == "no",
                      "Définir 'X11Forwarding no' si non indispensable."),
    "MaxAuthTries": ("6", lambda v: entier(v) is not None and 1 <= entier(v) <= 4,
                     "Définir 'MaxAuthTries' entre 1 et 4."),
    "Protocol": ("2", lambda v: v == "2",
                 "Définir 'Protocol 2' (ou retirer la directive, SSH-1 est obsolète)."),
    "PubkeyAuthentication": ("yes", lambda v: v == "yes",
                             "Définir 'PubkeyAuthentication yes'."),
    "ClientAliveInterval": ("0", lambda v: entier(v) is not None and 1 <= entier(v) <= 300,
                            "Définir 'ClientAliveInterval' entre 1 et 300 (0 = désactivé)."),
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
        cle, val = m.group(1).lower(), m.group(2).strip().strip('"')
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
    print(f"{'Directive':<24}{'Valeur':<22}{'Statut':<12}Recommandation")
    print("-" * 90)
    for nom, (defaut, conforme, reco) in REGLES.items():
        brute = valeurs.get(nom.lower())
        valeur = (brute if brute is not None else defaut).lower()
        affichage = brute if brute is not None else f"{defaut} (défaut)"
        ok = conforme(valeur)
        nb_ko += not ok
        print(f"{nom:<24}{affichage:<22}{'OK' if ok else 'À CORRIGER':<12}{'-' if ok else reco}")

    for a in avert:
        print(f"[!] {a}")
    print(f"\n{nb_ko} point(s) à corriger sur {len(REGLES)}.")
    return 1 if nb_ko else 0


if __name__ == "__main__":
    sys.exit(main())
```

Le script applique la règle « première occurrence gagnante » de sshd, utilise les valeurs par défaut d'OpenSSH pour les directives absentes, et ignore les blocs `Match` ainsi que les `Include` (avec un avertissement).
Les seuils sont de type durcissement CIS (`PermitRootLogin no`, `MaxAuthTries` ≤ 4, `ClientAliveInterval` entre 1 et 300) ; ajustez le dictionnaire `REGLES` selon votre politique.
Codes de sortie : 0 = conforme, 1 = au moins un point à corriger, 2 = erreur d'usage ou de lecture.