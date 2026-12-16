"""Étape 4 – Rapport Markdown, avec la section « Vérification humaine »."""
import json
from pathlib import Path

from validation import ligne

ICI = Path(__file__).resolve().parent


def affirmations_cles(analyse):
    """Liste stable des affirmations clés à vérifier par un humain : (identifiant, texte, preuves)."""
    out = [("G", f"Gravité globale : {analyse.get('gravite_globale')}", [])]
    for i in analyse.get("incidents", []):
        iid = i.get("id")
        out.append((f"{iid}-gravite", f"{iid} « {i.get('titre')} » : gravité {i.get('gravite')}", []))
        for k, e in enumerate(i.get("chronologie", []), 1):
            out.append((f"{iid}-E{k}", f"{e.get('heure')} – {e.get('evenement')}", e.get("preuves", [])))
        for t in i.get("techniques_attack", []):
            out.append((f"{iid}-{t.get('id')}", f"ATT&CK {t.get('id')} {t.get('nom')}", t.get("preuves", [])))
        for k, x in enumerate(i.get("iocs", []), 1):
            out.append((f"{iid}-IOC{k}", f"IoC {x.get('type')} : {x.get('valeur')}", x.get("preuves", [])))
    out.append(("LIENS", f"Liens entre incidents : {analyse.get('liens_entre_incidents')}", []))
    return out


def cell(v):
    return str(v).replace("|", "\\|").replace("\n", " ")


def generer(analyse, constats, iocs, meta, verifs_humaines):
    L = [f"# Rapport d'incident – triage automatisé des journaux du 14-15/10/2026", "",
         f"*Généré par `projet/pipeline.py` le {meta['date']} · LLM : Claude ({meta['modele']}, abonnement) · "
         f"{meta['essais']} appel(s) · données FICTIVES.*", "",
         "> Le LLM propose, l'humain valide : seuls les IoC marqués ✅ ont passé les contrôles automatiques ; "
         "la section « Vérification humaine » donne le verdict final.", "",
         "## Résumé", "", analyse.get("resume", ""), "",
         f"**Gravité globale (LLM) : {analyse.get('gravite_globale')}**", ""]
    for i in analyse.get("incidents", []):
        L += [f"## {i.get('id')} – {i.get('titre')}", "",
              f"Gravité : **{i.get('gravite')}** · Source : `{i.get('source_log')}` · Confiance du LLM : {i.get('confiance')}", "",
              "### Chronologie", "", "| Heure | Événement | Preuves |", "|---|---|---|"]
        L += [f"| {cell(e.get('heure'))} | {cell(e.get('evenement'))} | {', '.join(e.get('preuves', []))} |" for e in i.get("chronologie", [])]
        L += ["", "### IoC", "", "| Type | Valeur | Preuves | Contrôle auto |", "|---|---|---|---|"]
        for x in [x for x in iocs if x["incident"] == i.get("id")]:
            L.append(f"| {x.get('type')} | `{cell(x.get('valeur'))}` | {', '.join(x.get('preuves', []))} | "
                     f"{'✅ vérifié' if x['verification'] == 'vérifié' else '❌ ' + x['verification']} |")
        L += ["", "### Techniques ATT&CK", ""]
        L += [f"- **{t.get('id')}** {t.get('nom')} ({', '.join(t.get('preuves', []))})" for t in i.get("techniques_attack", [])]
        L += ["", "### Recommandations", ""] + [f"{k}. {r}" for k, r in enumerate(i.get("recommandations", []), 1)] + [""]
    L += ["## Liens entre incidents", "", str(analyse.get("liens_entre_incidents", "")), "",
          "## Limites", ""] + [f"- {x}" for x in analyse.get("limites", [])] + [""]
    nb_ko = sum(c["statut"] != "OK" for c in constats)
    L += ["## Validation automatique", "", f"{len(constats)} contrôles, **{nb_ko} en échec**.", "",
          "| Contrôle | Statut | Détail |", "|---|---|---|"]
    L += [f"| {c['controle']} | {'✅' if c['statut'] == 'OK' else '❌'} | {cell(c['detail'])} |" for c in constats if c["statut"] != "OK"]
    if not nb_ko:
        L.append("| tous | ✅ | aucun échec |")
    L += ["", "## Vérification humaine", "",
          "Pour chaque affirmation clé du LLM : verdict **OK / corrigé / rejeté** et justification, en revenant aux lignes de log.", "",
          "| # | Affirmation du LLM | Ligne(s) citée(s) | Verdict | Justification |", "|---|---|---|---|---|"]
    for aid, texte, preuves in affirmations_cles(analyse):
        v = verifs_humaines.get(aid, {})
        extrait = "<br>".join(f"{p} : `{cell((ligne(p) or '?')[:70])}`" for p in preuves[:2])
        L.append(f"| {aid} | {cell(texte)} | {extrait or '–'} | {v.get('verdict', '*à remplir*')} | {cell(v.get('justification', ''))} |")
    if verifs_humaines.get("_auteur"):
        L += ["", f"*{verifs_humaines['_auteur']}*"]
    return "\n".join(L) + "\n"
