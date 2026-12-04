"""Abschnittsweise schreiben: Fachexperte (A1–A9, C) und Marktanalyst (B1–B4) schreiben jeden Abschnitt in einem eigenen,
parallelen Aufruf – mit dem vollen Material, aber dem Auftrag, nur diesen einen Abschnitt in voller Tiefe auszuarbeiten.
Die Teilergebnisse werden so zusammengeführt, dass sie für alle folgenden Schritte (Marktanalyst, Gutachter, Lektor,
Prüfcode) genauso aussehen wie die Antwort eines einzelnen Aufrufs.

Nur im lokalen Ablauf (run_copilot.py); der n8n-Workflow schreibt weiterhin in einem Aufruf je Agent.
"""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HIER = Path(__file__).resolve().parent
_SCHEMA = json.loads((HIER / "knowledge" / "program" / "zim_application_schema.json").read_text(encoding="utf-8"))["abschnitte"]
ABSCHNITTE = {"fachexperte": [a for a in _SCHEMA if a["teil"] in ("A", "C")], "markt": [a for a in _SCHEMA if a["teil"] == "B"]}
PRIMAER = {"kopf": "A1", "kalkulation": "C"}  # Felder, die nur ein Aufruf liefern soll
PREFIX = {"fachexperte": "T", "markt": "M"}
PARALLEL = 5


def ziel_text(spanne):
    """'350–500' → 'mindestens 425, gern bis 500 Wörter' (Ziel: obere Hälfte der Spanne, damit der Antrag ~20 Seiten erreicht)."""
    import re
    z = [int(x) for x in re.findall(r"\d+", str(spanne))]
    if len(z) < 2:
        return f"{spanne} Wörter"
    rest = re.sub(r"^[\d\s–-]+", "", str(spanne)).strip()
    return f"mindestens {(z[0] + z[1]) // 2}, gern bis {z[1]} Wörter{(' ' + rest) if rest else ''}"


def auftrag(rolle, a):
    andere = ", ".join(x["id"] for x in ABSCHNITTE[rolle] if x["id"] != a["id"])
    zusatz = {"A1": " Liefere in diesem Aufruf auch den kopf (Vorhabentitel, Akronym).", "C": " Liefere in diesem Aufruf auch die kalkulation, die kostenvorschlaege (Sach- und Fremdkosten je Arbeitspaket) und den arbeitsplan_vorschlag (Arbeitspakete strukturiert für die Projektplanung)."}.get(a["id"], "")
    if a["id"] != "C" and rolle == "fachexperte":
        zusatz += " Die Felder kostenvorschlaege und arbeitsplan_vorschlag bleiben in diesem Aufruf leer (das macht der Aufruf für Teil C)."
    return (f"AUFTRAG DIESES AUFRUFS: Schreibe ausschließlich Abschnitt {a['id']} „{a['titel']}“ – vollständig, ausführlich und in der Tiefe eines "
            f"professionellen Antrags (Zielumfang {ziel_text(a.get('umfang_woerter', ''))}; der ganze Antrag soll rund 20 Seiten umfassen – Umfang durch Substanz, nie durch Füllsätze). Beantworte alle Leitfragen dieses Abschnitts: {' | '.join(a.get('leitfragen', []))}.\n"
            f"Die Abschnitte {andere} schreiben parallel andere Aufrufe: Gib in \"abschnitte\" genau EINEN Eintrag mit id \"{a['id']}\" aus und schreibe nichts, "
            f"was eindeutig in einen anderen Abschnitt gehört. Fragen, Rechercheaufträge, Rechnungen und Dossier-Einträge nur, soweit sie diesen Abschnitt betreffen.{zusatz}")


def _zusammenfuehren(rolle, teile):
    """teile: Liste (Abschnitt, Antwort-JSON). → ein JSON wie von einem Einzelaufruf."""
    out, abschnitte, rechnungen, n = {}, [], [], 0
    for a, j in teile:
        ab = next((x for x in j.get("abschnitte", []) if x.get("id") == a["id"]), None) or (j.get("abschnitte") or [{}])[0]
        ab = dict(ab, id=a["id"])
        # Rechnungen je Aufruf neu nummerieren (T1/M1 kämen sonst mehrfach vor), Platzhalter im Text mitziehen
        umbenennen = {}
        for r in j.get("rechnungen", []) or []:
            n += 1
            neu = f"{PREFIX[rolle]}{n}"
            umbenennen[r.get("id")] = neu
            rechnungen.append(dict(r, id=neu, abschnitt_id=a["id"]))
        if umbenennen:
            ersetze = lambda t: re.sub(r"⟨\s*([A-Z]\d+)\s*⟩", lambda m: "⟨" + umbenennen.get(m.group(1), m.group(1)) + "⟩", str(t or ""))
            ab["text"] = ersetze(ab.get("text"))
            ab["aussagen"] = [dict(x, satz=ersetze(x.get("satz"))) for x in ab.get("aussagen", [])]
        abschnitte.append(ab)
        for k, v in j.items():
            if k in ("abschnitte", "rechnungen"):
                continue
            if k in PRIMAER:
                if a["id"] == PRIMAER[k] or k not in out or not out[k]:
                    if v:
                        out[k] = v
            elif isinstance(v, list):
                bisher = out.setdefault(k, [])
                sicht = {json.dumps(x, sort_keys=True, ensure_ascii=False) for x in bisher}
                bisher.extend(x for x in v if json.dumps(x, sort_keys=True, ensure_ascii=False) not in sicht)
            elif isinstance(v, str):
                if v.strip() and v.strip() not in (out.get(k) or ""):
                    out[k] = ((out.get(k) or "") + " " + v.strip()).strip()
            elif k not in out:
                out[k] = v
    out["abschnitte"] = abschnitte
    if rolle == "markt" or rechnungen:
        out["rechnungen"] = rechnungen
    return out


def schreiben(client, body, rolle, protokoll=print):
    """Führt die Abschnittsaufrufe parallel aus. → Antwort im Format einer chat.completion (choices/usage) für die Folgeschritte."""
    abschnitte = ABSCHNITTE[rolle]

    def eins(a):
        b = dict(body, messages=list(body["messages"]) + [{"role": "user", "content": auftrag(rolle, a)}])
        r = client.chat.completions.create(**b).model_dump()
        return a, json.loads(r["choices"][0]["message"]["content"]), r.get("usage") or {}

    with ThreadPoolExecutor(max_workers=PARALLEL) as ex:
        ergebnisse = list(ex.map(eins, abschnitte))
    merged = _zusammenfuehren(rolle, [(a, j) for a, j, _ in ergebnisse])
    usage = {"prompt_tokens": sum(u.get("prompt_tokens", 0) for _, _, u in ergebnisse), "completion_tokens": sum(u.get("completion_tokens", 0) for _, _, u in ergebnisse)}
    usage["total_tokens"] = usage["prompt_tokens"] + usage["completion_tokens"]
    woerter = {a["id"]: len(str(next((x.get("text", "") for x in merged["abschnitte"] if x["id"] == a["id"]), "")).split()) for a in abschnitte}
    protokoll(f"     abschnittsweise ({len(abschnitte)} Aufrufe, {PARALLEL} parallel): " + ", ".join(f"{k} {v} W." for k, v in woerter.items()))
    return {"id": "abschnittsweise-" + rolle, "object": "chat.completion", "model": body.get("model"), "abschnittsweise": True,
            "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": json.dumps(merged, ensure_ascii=False)}}], "usage": usage}
