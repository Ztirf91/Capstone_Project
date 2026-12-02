"""Gezielte KI-Anpassung einzelner Antragsteile ohne neuen Gesamtlauf.

teil_c_anpassen: Die Projektplanung wurde in der App geändert → der Fließtext von Teil C (Arbeitsplan) wird an die neue
Planung angepasst, damit Text und Tabellen im Antrag übereinstimmen. Minimal-invasiv:
  1. Der Code ermittelt, was sich geändert hat (planung_aenderungen) – nur das bekommt die KI als Auftrag.
  2. Der Code sichert danach Absätze nicht betroffener Arbeitspakete wörtlich (absaetze_schuetzen).
Zahlen nur aus der Planung (Dokument P).
"""
import json
import os
import re
import subprocess
from pathlib import Path

from dotenv import load_dotenv

N8N = Path(__file__).resolve().parent.parent
load_dotenv(N8N.parent / ".env")

SYSTEM = """Du bist der technische Fachexperte eines ZIM-Antrags-Co-Piloten. Die Projektplanung des Unternehmens (Dokument P) wurde geändert.
Du bekommst die LISTE DER ÄNDERUNGEN. Passe den Text von Teil C (Arbeitsplan) NUR an diesen Stellen an.

REGELN
- Ändere ausschließlich Sätze, die von einer Änderung der Liste betroffen sind (z. B. Zeitraum, Personenmonate, Titel, Meilenstein, Kosten). Alle übrigen Sätze bleiben Wort für Wort gleich – nicht kürzen, nicht umformulieren, keine Stichworte aus P übernehmen, wo der Text ausführlicher ist.
- Neues Arbeitspaket: eigenen Absatz im Stil der übrigen schreiben. Entferntes Arbeitspaket: Absatz streichen.
- Zahlen, Zeiträume und Namen nur aus Dokument P – nichts erfinden, nichts schätzen. Was dort fehlt, bleibt [OFFEN: …].
- Zeitangaben wie im bisherigen Text (Projektmonate „Monat 1 bis 8“); keine Kalenderdaten erfinden.
- Keine Kennzeichnungen wie [Kundenangabe], keine Quellennummern, keine Werbesprache. Antragsstimme, dritte Person.
- Absätze mit Leerzeile trennen (je Arbeitspaket ein Absatz, wie bisher).
Antworte ausschließlich im JSON-Format: {"text": "...", "aenderungen": ["kurz, was geändert wurde", ...]}."""

SCHEMA = {"type": "json_schema", "json_schema": {"name": "teil_c", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": ["text", "aenderungen"],
    "properties": {"text": {"type": "string"}, "aenderungen": {"type": "array", "items": {"type": "string"}}}}}}

ABSATZ = re.compile(r"\n\s*\n")
AP_ANFANG = re.compile(r"\s*(AP\s*\d+)")


def planung_dokument(roh_form):
    """Dokument P (Planung als Text), genau so, wie die Agenten es sehen – berechnet vom Projektakte-Knoten."""
    r = subprocess.run(["node", str(N8N / "n8n_sim.js")], input=json.dumps({"cmd": "akte", "form": roh_form, "antworten": {}}, ensure_ascii=False),
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(r.stderr[-400:])
    return next((d["text"] for d in json.loads(r.stdout).get("dokumente", []) if d["id"] == "P"), "")


def planung_aenderungen(alt, neu):
    """Was sich zwischen zwei Planungen geändert hat – lesbare Liste. → (Liste, betroffene AP-IDs; "*" = alles betroffen)"""
    alt, neu = alt or {}, neu or {}
    pers = {p["id"]: p.get("rolle", p["id"]) for p in (alt.get("personal") or []) + (neu.get("personal") or [])}
    A = {a["id"]: a for a in alt.get("arbeitspakete") or []}
    N = {a["id"]: a for a in neu.get("arbeitspakete") or []}
    pm = lambda a: {pers.get(z["person"], z["person"]): z.get("pm") for z in a.get("personal", [])}
    kost = lambda a: {k.get("bezeichnung"): k.get("betrag_eur") for k in a.get("kosten", [])}
    out, betroffen = [], set()
    for i in sorted(set(A) | set(N)):
        a, n = A.get(i), N.get(i)
        if not a:
            out.append(f"{i} neu: „{n.get('titel')}“, Monat {n.get('start_monat')} bis {n.get('ende_monat')}"); betroffen.add(i); continue
        if not n:
            out.append(f"{i} „{a.get('titel')}“ entfällt"); betroffen.add(i); continue
        for feld, name in (("titel", "Titel"), ("start_monat", "Beginn (Projektmonat)"), ("ende_monat", "Ende (Projektmonat)"), ("ziel", "Ziel")):
            if a.get(feld) != n.get(feld):
                out.append(f"{i}: {name} {a.get(feld)!r} → {n.get(feld)!r}"); betroffen.add(i)
        if a.get("taetigkeiten") != n.get("taetigkeiten"):
            out.append(f"{i}: Tätigkeiten jetzt: {'; '.join(n.get('taetigkeiten') or [])}"); betroffen.add(i)
        if a.get("meilensteine") != n.get("meilensteine"):
            out.append(f"{i}: Meilensteine jetzt: " + "; ".join(f"Monat {m['monat']}: {m['text']}" for m in n.get("meilensteine") or [])); betroffen.add(i)
        if pm(a) != pm(n):
            out.append(f"{i}: Personenmonate {pm(a)} → {pm(n)}"); betroffen.add(i)
        if kost(a) != kost(n):
            out.append(f"{i}: Kosten {kost(a)} → {kost(n)}"); betroffen.add(i)
    for feld, name in (("projektstart", "Projektstart"), ("laufzeit_monate", "Laufzeit (Monate)")):
        va, vn = (alt.get("projekt") or {}).get(feld), (neu.get("projekt") or {}).get(feld)
        if va != vn:
            out.append(f"Projekt: {name} {va} → {vn}"); betroffen.add("*")
    rollen_alt = {p["id"]: p.get("rolle") for p in alt.get("personal") or []}
    rollen_neu = {p["id"]: p.get("rolle") for p in neu.get("personal") or []}
    if rollen_alt != rollen_neu:
        out.append(f"Personal: {rollen_alt} → {rollen_neu}"); betroffen.add("*")
    return out, betroffen


def absaetze_schuetzen(alt, neu, betroffen):
    """Code-Sicherung: Absätze zu nicht betroffenen Arbeitspaketen bleiben wörtlich wie vorher."""
    if "*" in betroffen:
        return neu
    ap = lambda t: (AP_ANFANG.match(t).group(1).replace(" ", "") if AP_ANFANG.match(t) else None)
    alte = {ap(x): x for x in ABSATZ.split(alt) if ap(x)}
    teile = [alte[ap(x)] if ap(x) and ap(x) not in betroffen and ap(x) in alte else x for x in ABSATZ.split(neu)]
    return "\n\n".join(t.strip() for t in teile if t.strip())


def teil_c_anpassen(text_bisher, roh_form, aenderungen=None, betroffen=None):
    """→ (neuer Text, Liste der Änderungen laut KI). Nutzt das Modell des Fachexperten (model_config.json)."""
    from openai import OpenAI
    cfg = json.loads((N8N / "model_config.json").read_text(encoding="utf-8"))["fachexperte"]
    p_text = planung_dokument(roh_form)
    if not p_text:
        raise RuntimeError("Keine Projektplanung (Dokument P) vorhanden")
    client = OpenAI(timeout=240, max_retries=2, api_key=os.getenv("OPENAI_API_KEY"))
    liste = aenderungen or ["(nicht ermittelt – nur Abweichungen zu Dokument P korrigieren)"]
    r = client.chat.completions.create(model=cfg["model"], reasoning_effort=cfg["reasoning_effort"], response_format=SCHEMA, messages=[
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": "LISTE DER ÄNDERUNGEN:\n- " + "\n- ".join(liste)
         + "\n\n=====\nNEUE PROJEKTPLANUNG (Dokument P, nur zum Nachschlagen):\n" + p_text + "\n\n=====\nBISHERIGER TEXT TEIL C:\n" + text_bisher}])
    j = json.loads(r.choices[0].message.content)
    return absaetze_schuetzen(text_bisher, j["text"].strip(), betroffen or {"*"}), j.get("aenderungen", [])
