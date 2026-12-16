"""Client LLM minimal, compatible avec toute API de type OpenAI (/chat/completions).

Configuration (variables d'environnement, ou fichier .env à côté du script) :
  LLM_BASE_URL  Gemini : https://generativelanguage.googleapis.com/v1beta/openai
                Ollama : http://localhost:11434/v1
  LLM_API_KEY   votre clé d'API (vide pour un modèle local)
  LLM_MODEL     nom du modèle (voir `python llm_client.py modeles`)

Ne JAMAIS écrire la clé dans le code ni la pousser sur GitHub (.env doit être dans .gitignore).

Usage de test :
  python llm_client.py modeles   # liste les modèles disponibles avec votre clé
  python llm_client.py test      # envoie un message de test
"""
import os
import sys
import time
from pathlib import Path

import requests


def _charger_env():
    """Lit un fichier .env simple (CLE=valeur) sans dépendance externe."""
    for dossier in (Path.cwd(), Path(__file__).resolve().parent):
        chemin = dossier / ".env"
        if chemin.is_file():
            for ligne in chemin.read_text(encoding="utf-8").splitlines():
                ligne = ligne.strip()
                if not ligne or ligne.startswith("#") or "=" not in ligne:
                    continue
                cle, valeur = ligne.split("=", 1)
                os.environ.setdefault(cle.strip(), valeur.strip().strip('"').strip("'"))
            return


_charger_env()


def _config():
    base = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/")
    key = os.environ.get("LLM_API_KEY", "")
    model = os.environ.get("LLM_MODEL", "")
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    return base, model, headers


def ask(messages, temperature=0.0, timeout=120, max_retries=3):
    """Envoie une conversation (liste de {role, content}) et renvoie le texte de la réponse.

    Réessaie automatiquement avec une attente croissante en cas de quota dépassé (429)
    ou de service momentanément indisponible (500/503), fréquents avec les offres gratuites.
    """
    base, model, headers = _config()
    if not model:
        raise RuntimeError("LLM_MODEL n'est pas défini (voir .env ou `python llm_client.py modeles`).")
    payload = {"model": model, "messages": messages, "temperature": temperature}
    for tentative in range(max_retries + 1):
        r = requests.post(f"{base}/chat/completions", headers=headers, json=payload, timeout=timeout)
        if r.status_code in (429, 500, 503) and tentative < max_retries:
            attente = float(r.headers.get("Retry-After", 0) or 0) or 5 * (2 ** tentative)
            print(f"[llm_client] HTTP {r.status_code}, nouvelle tentative dans {attente:.0f} s...", file=sys.stderr)
            time.sleep(attente)
            continue
        if not r.ok:
            raise RuntimeError(f"Erreur API HTTP {r.status_code} : {r.text[:300]}")
        return r.json()["choices"][0]["message"]["content"]


def lister_modeles():
    """Renvoie la liste des identifiants de modèles accessibles avec la clé configurée."""
    base, _, headers = _config()
    r = requests.get(f"{base}/models", headers=headers, timeout=30)
    if not r.ok:
        raise RuntimeError(f"Erreur API HTTP {r.status_code} : {r.text[:300]}")
    return sorted(m["id"].removeprefix("models/") for m in r.json().get("data", []))


if __name__ == "__main__":
    commande = sys.argv[1] if len(sys.argv) > 1 else "test"
    if commande == "modeles":
        for nom in lister_modeles():
            print(nom)
    else:
        print(ask([{"role": "user", "content": "Réponds uniquement par le mot : OK"}]))
