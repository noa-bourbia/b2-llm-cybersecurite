"""Client LLM du TP, adapté pour passer par l'ABONNEMENT Claude (Claude Code), sans clé d'API.

Version d'origine (API compatible OpenAI, clé Gemini) : annexes/job07/llm_client.py.
Méthode reprise de Constellation Genesis (server/pilote-claude.js et server/env-claude.js), réécrite en Python.
Ici, chaque appel lance `claude -p` (Claude Code en mode non interactif), connecté avec le compte Claude
de l'utilisateur. Aucune clé n'est lue ni envoyée : ANTHROPIC_API_KEY / ANTHROPIC_AUTH_TOKEN sont même
retirées de l'environnement du processus, pour être sûr que l'abonnement est utilisé.

Même interface que l'original : ask(messages, temperature, timeout, max_retries) -> str.

Prérequis : Claude Code installé et connecté (`claude` puis /login une fois).

Configuration (variables d'environnement, ou fichier .env à côté du script, facultatif) :
  LLM_BACKEND   claude (défaut) | ollama
  LLM_MODEL     claude : alias du modèle (sonnet, haiku, opus...). Défaut : sonnet
                ollama : nom du modèle local (ex. llama3.1:8b)
  LLM_BASE_URL  ollama seulement (défaut http://localhost:11434/v1)

Usage de test :
  python llm_client.py modeles   # rappelle les alias utilisables
  python llm_client.py test      # envoie un message de test (doit afficher OK)

Limites connues (à citer dans les rendus) :
  - `claude -p` ne règle pas la température : le paramètre `temperature` est accepté mais ignoré
    avec le backend claude (il reste appliqué avec ollama).
  - `claude -p` est mono-tour : une conversation à plusieurs messages est mise à plat en un seul texte
    (le message système, lui, reste un vrai prompt système via --system-prompt).
  - Le quota est celui de l'abonnement (limite d'usage sur une fenêtre de temps), pas un 429 HTTP.

Sécurité de l'appel (checklist du job 06) : subprocess SANS shell (liste d'arguments), aucun outil
(--tools ""), aucun serveur MCP, pas de session sauvegardée, dossier de travail temporaire vide.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ALIAS_CLAUDE = ["sonnet", "haiku", "opus"]
MODELE_DEFAUT = "sonnet"
CLES_RETIREES = {"ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"}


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


class ErreurLLM(RuntimeError):
    pass


class ErreurConfig(ErreurLLM):
    """Problème de configuration : inutile de réessayer."""


def _modele():
    m = os.environ.get("LLM_MODEL", "").strip() or MODELE_DEFAUT
    # Un nom de modèle, jamais une option glissée dans la config (ex. "--tools=Bash").
    if m.startswith("-") or not all(c.isalnum() or c in "._-:[]" for c in m):
        raise ErreurConfig(f"LLM_MODEL invalide : {m!r}")
    return m


def _mettre_a_plat(messages):
    """Sépare le message système et transforme le reste de la conversation en un seul texte."""
    systeme = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    tours = [m for m in messages if m["role"] != "system"]
    if len(tours) == 1:
        return systeme, tours[0]["content"]
    etiquettes = {"user": "Utilisateur", "assistant": "Assistant"}
    lignes = ["Historique de la conversation (le dernier message Utilisateur est celui auquel tu réponds) :", ""]
    for m in tours:
        lignes.append(f"[{etiquettes.get(m['role'], m['role'])}]\n{m['content']}\n")
    return systeme, "\n".join(lignes)


def _ask_claude(messages, timeout):
    exe = shutil.which("claude")
    if not exe:
        raise ErreurConfig("Commande `claude` introuvable : installez Claude Code et connectez-vous (/login).")
    systeme, texte = _mettre_a_plat(messages)
    args = [exe, "-p", "--output-format", "json",
            "--tools", "", "--strict-mcp-config", "--no-session-persistence",
            "--model", _modele(),
            "--system-prompt", systeme or "Tu es un assistant."]
    env = {k: v for k, v in os.environ.items() if k.upper() not in CLES_RETIREES}
    with tempfile.TemporaryDirectory(prefix="tp-llm-") as vide:
        try:
            r = subprocess.run(args, input=texte, capture_output=True, text=True, encoding="utf-8",
                               timeout=timeout, cwd=vide, env=env)
        except subprocess.TimeoutExpired:
            raise ErreurLLM(f"délai dépassé ({timeout} s)")
    try:
        sortie = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise ErreurLLM(f"sortie illisible de claude (code {r.returncode}) : {(r.stdout or r.stderr)[:300]}")
    if sortie.get("is_error") or r.returncode != 0:
        raise ErreurLLM(f"claude a renvoyé une erreur : {str(sortie.get('result'))[:300]}")
    return sortie.get("result", "")


def _ask_ollama(messages, temperature, timeout):
    import requests  # seulement pour le backend local
    base = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/")
    payload = {"model": _modele(), "messages": messages, "temperature": temperature}
    r = requests.post(f"{base}/chat/completions", json=payload, timeout=timeout)
    if not r.ok:
        raise ErreurLLM(f"Erreur API HTTP {r.status_code} : {r.text[:300]}")
    return r.json()["choices"][0]["message"]["content"]


def ask(messages, temperature=0.0, timeout=120, max_retries=3):
    """Envoie une conversation (liste de {role, content}) et renvoie le texte de la réponse.

    Réessaie avec une attente croissante si l'appel échoue (limite d'usage atteinte, réseau...).
    """
    backend = os.environ.get("LLM_BACKEND", "claude").strip().lower()
    for tentative in range(max_retries + 1):
        try:
            if backend == "ollama":
                return _ask_ollama(messages, temperature, timeout)
            return _ask_claude(messages, timeout)
        except ErreurLLM as e:
            if isinstance(e, ErreurConfig) or tentative >= max_retries:
                raise
            attente = 5 * (2 ** tentative)
            print(f"[llm_client] {e} — nouvelle tentative dans {attente} s...", file=sys.stderr)
            time.sleep(attente)


def lister_modeles():
    if os.environ.get("LLM_BACKEND", "claude").strip().lower() == "ollama":
        import requests
        base = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/")
        r = requests.get(f"{base}/models", timeout=30)
        r.raise_for_status()
        return sorted(m["id"] for m in r.json().get("data", []))
    return ALIAS_CLAUDE


if __name__ == "__main__":
    commande = sys.argv[1] if len(sys.argv) > 1 else "test"
    if commande == "modeles":
        for nom in lister_modeles():
            print(nom)
    else:
        print(ask([{"role": "user", "content": "Réponds uniquement par le mot : OK"}]))
