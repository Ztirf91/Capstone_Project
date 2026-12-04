"""Führt den n8n-PoC außerhalb von n8n aus – mit der Logik AUS workflow.json (via n8n_sim.js).

Nur der KI-Aufruf passiert hier. Mit LANGSMITH_API_KEY in .env wird jeder Lauf als nachvollziehbarer Trace
in LangSmith aufgezeichnet ("Glasbox statt Blackbox"):

  ZIM-Co-Pilot (Lauf)                       <- Metadaten: Fall, Modell je Agent, Version; Kennzahlen als Feedback
   ├─ 0a Kundendaten (Project Knowledge)    <- was der Kunde geliefert hat (M, N1, U1)
   ├─ 0b ZIM Knowledge Base (Program Kn.)   <- welche öffentlichen Quellen/Regeln die KI bekommt
   ├─ 1 Analyst → 1b Strategy → 2a Fachexperte → 2b Marktanalyst → Reviewer → Editor
   └─ Belegprüfung (Code) + Beraterblatt Gates A–D

  python n8n/run_copilot.py                                   # Fall A (Demo-Dossier)
  python n8n/run_copilot.py --fall knowledge/projektwissen/fall_b_faserkreis.json
"""
import argparse
import base64
import json
import os
import subprocess
import time
import uuid
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

HERE = Path(__file__).resolve().parent
load_dotenv(HERE.parent / ".env")
client = OpenAI(timeout=240, max_retries=3)  # 20 min je Anfrage (Writer braucht bis ~10 min); hängende Anfragen (z. B. nach Ruhezustand) werden wiederholt
LS = bool(os.getenv("LANGSMITH_API_KEY"))
if LS:
    os.environ.setdefault("LANGSMITH_TRACING", "true")
    os.environ.setdefault("LANGSMITH_PROJECT", "glasbox-zim-copilot")
    from langsmith import Client, traceable
    from langsmith.wrappers import wrap_openai
    client = wrap_openai(client)
else:
    def traceable(**_kw):
        return lambda f: f

CFG = json.loads((HERE / "model_config.json").read_text(encoding="utf-8"))
ABSCHNITTSWEISE = {"fachexperte", "markt"}  # jeder Abschnitt ein eigener, paralleler Aufruf (mehr Tiefe je Abschnitt)
ROLLEN = [("KI 1 · Analyst", "analyst", "1 Analyst & Steckbrief", ["zim_rules", "zim_application_schema", "evidence_policy"], []),
          ("KI 1a · Websuche", "websuche", "1a Websuche (vertrauenswürdige Quellen)", ["vertrauenswuerdige_quellen"], ["Suchanfragen", "Steckbrief"]),
          ("KI 1b · Strategy", "strategy", "1b Strategy (Gate A)", ["zim_reviewer_criteria", "zim_rules", "evidence_policy"], ["Analyse"]),
          ("KI 2a · Fachexperte", "fachexperte", "2a Technischer Fachexperte (Teil A + C)", ["zim_application_schema", "zim_rules", "research_sources", "evidence_policy"], ["Analyse", "Strategy"]),
          ("KI 2b · Marktanalyst", "markt", "2b Marktanalyst (Teil B)", ["zim_application_schema", "zim_rules", "research_sources", "evidence_policy"], ["Analyse", "Strategy", "Technikteil"]),
          ("KI 2c · Nachrecherche", "nachrecherche", "2c Nachrecherche (Lücken aus dem Entwurf)", ["vertrauenswuerdige_quellen"], ["Recherchebedarf", "Fachdossier"]),
          ("KI 3 · Reviewer", "reviewer", "3 Reviewer", ["zim_reviewer_criteria", "zim_rules"], ["Entwurf", "Steckbrief", "Strategy"]),
          ("KI 4 · Editor", "editor", "4 Editor", ["zim_application_schema", "evidence_policy"], ["Entwurf", "Rechnungen", "Gutachten", "Strategy"])]


def sim(**kw):
    out = subprocess.run(["node", str(HERE / "n8n_sim.js")], input=json.dumps(kw, ensure_ascii=False),
                         capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


@traceable(name="0a Kundendaten (Project Knowledge)", run_type="retriever")
def kundendaten(form):
    """Zeigt im Trace, welche Kundeninformationen in den Lauf gehen – einzige Quelle für Projektfakten."""
    docs = [{"id": "M", "inhalt": {k: form.get(k) for k in ("firma", "standort", "beschaeftigte", "geplante_kosten_eur", "antragsdatum", "projektstart", "laufzeit_monate")}},
            {"id": "N1", "inhalt": form.get("notizen", "")}]
    if str(form.get("antworten_runde2") or "").strip():
        docs.append({"id": "N2", "inhalt": form.get("antworten_runde2")})
    if str(form.get("gate_b_freigabe") or "").strip():
        docs.append({"id": "R1", "inhalt": form.get("gate_b_freigabe")})
    docs.append({"id": "U1", "inhalt": form.get("unterlagen", "")})
    return {"dokumente": docs, "vorhandene_unterlagen": form.get("vorhandene_unterlagen", []),
            "hinweis": "M/N1/U1 und optional N2 (Runde 2) + R1 (Gate-B-Freigabe). Getrennt von der öffentlichen Wissensbasis."}


@traceable(name="0b ZIM Knowledge Base (Program Knowledge)", run_type="retriever")
def wissensbasis():
    """Zeigt im Trace, welches öffentliche Förderwissen die Agenten bekommen."""
    src = json.loads((HERE / "knowledge" / "program" / "sources.json").read_text(encoding="utf-8"))
    return {"quellen": [{"id": q["id"], "titel": q["titel"], "typ": q["typ"], "status": q["status"]} for q in src["quellen"]],
            "dateien": ["zim_rules.md", "zim_application_schema.json", "zim_reviewer_criteria.md", "evidence_policy.md", "research_sources.md", "expert_backed.md", "privacy_trust.md", "sources.json"],
            "einbettung": "direkt in die Prompts (kein Vektorspeicher); in n8n als Knoten 'ZIM Knowledge Base'"}


def antwort_text(r):
    """Text einer Modellantwort: Chat-API (choices) oder Responses-API (output → message)."""
    if r.get("choices"):
        return r["choices"][0]["message"]["content"]
    return "".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message" for c in o.get("content", []))


def agent(knoten, rolle, titel, kb_teile, vorgaenger, form, antworten):
    @traceable(name=titel, run_type="chain", metadata={"modell": CFG[rolle]["model"], "reasoning_effort": CFG[rolle]["reasoning_effort"]})
    def _agent(liest):
        t0 = time.time()
        body = sim(cmd=knoten, form=form, antworten=antworten)
        if rolle in ABSCHNITTSWEISE:
            import abschnittsweise
            r = abschnittsweise.schreiben(client, body, rolle)
        else:
            r = (client.responses.create(**body) if "tools" in body else client.chat.completions.create(**body)).model_dump()
        u = r.get("usage") or {}
        print(f"  {titel}: {time.time() - t0:.0f} s, {u.get('prompt_tokens', u.get('input_tokens'))} in / {u.get('completion_tokens', u.get('output_tokens'))} out")
        return {"ergebnis": json.loads(antwort_text(r)), "_roh": r}
    out = _agent({"agent": titel, "program_knowledge": kb_teile, "project_knowledge": ["M Stammdaten", "N1 Gesprächsnotizen", "U1 Unterlagen"], "von_vorgaengern": vorgaenger})
    return out["_roh"]


@traceable(name="1a Recherche (Quellenprüfung, Code, keine KI)", run_type="retriever")
def recherche(form, antworten):
    """Prüft die Fundstellen der Websuche durch eigenen Seitenabruf (Zitat muss wörtlich auf der Seite stehen)."""
    r = sim(cmd="recherche", form=form, antworten=antworten)
    print(f"  1a Recherche: {len(r.get('anfragen', []))} Anfragen, {len(r.get('kandidaten', []))} Kandidaten" + (f", Fehler: {r['fehler']}" if r.get("fehler") else ""))
    return r


@traceable(name="2c Nachrecherche (Quellenprüfung, Code, keine KI)", run_type="retriever")
def nachrecherche(form, antworten):
    """Prüft die Fundstellen der Nachrecherche zu den Lücken aus dem Entwurf (Zitat muss wörtlich auf der Seite stehen)."""
    r = sim(cmd="nachrecherche", form=form, antworten=antworten)
    neu = r.get("nachrecherche_neu", [])
    print(f"  2c Nachrecherche geprüft: {r.get('nachrecherche_gesucht', 0)} Fundstellen, {len(neu)} neue Quellen")
    for k in neu:
        print(f"     {k['id']} {k.get('quelle', '')} – zu: {str(k.get('zu_frage', ''))[:90]}")
    return r


@traceable(name="5 Belegprüfung (Code, keine KI)", run_type="tool")
def belegpruefung(form, antworten):
    item = sim(cmd="code", form=form, antworten=antworten)
    j = item["json"]
    sichtbar = {k: j[k] for k in ("status", "einreichungsreif", "checks", "foerderfaehigkeit", "bewertung", "menschlich_pruefen")}
    sichtbar["kalkulation"] = {k: j["kalkulation"][k] for k in ("personenmonate_summe", "vollzeitaequivalent", "auftraege_summe_eur", "anteil_auftraege")}
    sichtbar["fragen"] = [f'{f["id"]} ({f["adressat"]}, Prio {f["prioritaet"]}): {f["frage"]}' for f in j["fragen"]]
    sichtbar["befunde"] = [f'{a["id"]}: {"; ".join(x["befunde"])} – „{x["satz"]}“' for a in j["abschnitte"] for x in a["aussagen"] if not x["ok"]]
    return {"anzeige": sichtbar, "_item": item}


@traceable(name="ZIM-Co-Pilot (PoC v4.2 expert-backed)", run_type="chain")
def lauf(form, fall):
    kundendaten(form)
    wissensbasis()
    antworten = {}
    for knoten, rolle, titel, kb, vg in ROLLEN:
        antworten[knoten] = agent(knoten, rolle, titel, kb, vg, form, antworten)
        if knoten == "KI 1a · Websuche":
            antworten["Recherche (Quellenprüfung)"] = recherche(form, antworten)
        if knoten == "KI 2c · Nachrecherche":
            antworten["Nachrecherche (Quellenprüfung)"] = nachrecherche(form, antworten)
    pr = belegpruefung(form, antworten)
    # Offene Fragen mit den neuen Inputs abgleichen (Antworten stehen meist unsortiert in Notizen und Mails)
    try:
        import fragen_buendeln
        ab, bericht = fragen_buendeln.abgleichen(client, {**CFG["reviewer"], "reasoning_effort": "medium"}, pr["_item"]["json"])
        print(f"  Fragen abgleichen: {bericht}")
        if ab:
            form["fragen_abgleich"] = ab
            pr = belegpruefung(form, antworten)
    except Exception as ex:  # Verbesserung, kein Pflichtschritt – ohne Abgleich gilt die Zuordnung je Frage
        print(f"  Fragen abgleichen übersprungen: {ex}")
    # Fragen an den Kunden bündeln (Doppelungen, schon Beantwortetes) – danach Prüfcode erneut (ohne KI-Kosten)
    try:
        import fragen_buendeln
        b, bericht = fragen_buendeln.buendeln(client, {**CFG["reviewer"], "reasoning_effort": "medium"}, pr["_item"]["json"])
        print(f"  Fragen bündeln: {bericht}")
        if b:
            form["fragen_buendelung"] = b
            pr = belegpruefung(form, antworten)
    except Exception as ex:  # Bündeln ist eine Verbesserung, kein Pflichtschritt
        print(f"  Fragen bündeln übersprungen: {ex}")
    return pr["_item"]["json"]["status"], pr["_item"], antworten


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--akte", help="optional: Projektakte vom letzten Treffen (JSON-Datei)")
    ap.add_argument("--frist", help="optional: Abgabefrist YYYY-MM-DD")
    ap.add_argument("--freigeben", help="optional: Literatur-Kandidaten freigeben, z. B. \"K1, K4\"")
    ap.add_argument("--datum", help="optional: Datum dieses Treffens YYYY-MM-DD")
    ap.add_argument("--out", help="optional: Ausgabeordner (Standard: demo/<fall>)")
    ap.add_argument("--stufe", default="", help="optional: Messstufe als Tag im Trace (z. B. stufe0)")
    ap.add_argument("--planung", help="optional: JSON mit Projektplanung (z. B. knowledge/projektwissen/fall_b_faserkreis_planung.json)")
    ap.add_argument("--fall", default=str(HERE / "knowledge" / "projektwissen" / "demo_dossier.json"))
    a = ap.parse_args()
    d = json.loads(Path(a.fall).read_text(encoding="utf-8"))
    form = {k: v for k, v in d["stammdaten"].items() if k != "projekttyp"}
    form["notizen"] = d["notizen"]
    form["vorhandene_unterlagen"] = d.get("vorhandene_unterlagen", [])
    form["unterlagen"] = "\n\n".join(u["titel"] + "\n" + u["text"] for u in d.get("unterlagen", []))
    if d.get("steckbrief"):
        form["steckbrief_json"] = json.dumps(d["steckbrief"], ensure_ascii=False)
    if d.get("eingaenge"):
        form["eingaenge"] = json.dumps(d["eingaenge"], ensure_ascii=False)
    if d.get("berater_fassung"):
        form["berater_fassung"] = json.dumps(d["berater_fassung"], ensure_ascii=False)
    if d.get("abbildungen"):  # vom Berater übernommene Abbildungen (Pfade) → als Base64 ins Formular, der Prüfcode bettet sie in Word ein
        import base64 as _b64
        form["abbildungen"] = json.dumps([{**{k: v for k, v in x.items() if k != "pfad"}, "b64": _b64.b64encode(Path(x["pfad"]).read_bytes()).decode()}
                                          for x in d["abbildungen"] if Path(x.get("pfad", "")).exists()], ensure_ascii=False)
    if d.get("hausregeln"):  # freigegebene Erfahrungsregeln der Beratung (aus Bescheiden und Berater-Feedback)
        form["hausregeln"] = d["hausregeln"]
    if d.get("berater_hinweis"):  # Notiz aus dem Berater-Urteil: Arbeitsauftrag an den Lektor (keine Fakten)
        form["berater_hinweis"] = d["berater_hinweis"]
    if a.akte:
        form["projektakte_json"] = Path(a.akte).read_text(encoding="utf-8")
    if a.frist:
        form["abgabefrist"] = a.frist
    if a.datum:
        form["treffen_datum"] = a.datum
    if a.freigeben:
        form["quellen_freigeben"] = a.freigeben
    if a.planung:
        pl = json.loads(Path(a.planung).read_text(encoding="utf-8"))
        form["planung"] = pl.get("planung", pl)
    elif d.get("planung"):
        form["planung"] = d["planung"]
    if d.get("antworten_runde2"):
        a2 = d["antworten_runde2"]
        form["antworten_runde2"] = "\n".join(f"{k}: {v}" for k, v in a2.items()) if isinstance(a2, dict) else str(a2)
    if d.get("gate_b_freigabe"):
        g2 = d["gate_b_freigabe"]
        if isinstance(g2, dict):
            lines = []
            for row in g2.get("vergleich_stand_technik", []) + g2.get("markt_bedarf", []):
                lines.append(" | ".join(str(row.get(k, "")) for k in row))
            form["gate_b_freigabe"] = "\n".join(lines) if lines else json.dumps(g2, ensure_ascii=False)
        else:
            form["gate_b_freigabe"] = str(g2)
    fall = Path(a.fall).stem
    run_id = uuid.uuid4()
    t0 = time.time()
    extra = {"langsmith_extra": {"run_id": run_id, "metadata": {"fall": fall, "version": "PoC v4.2", "modelle": CFG}, "tags": ["glasbox", "zim", "expert-backed", fall] + ([a.stufe] if a.stufe else [])}} if LS else {}
    _, item, roh = lauf(form, fall, **extra)
    res, binary = item["json"], item.get("binary", {})
    res["laufzeit_s"] = round(time.time() - t0)
    res["usage"] = {k: v["usage"] for k, v in roh.items() if isinstance(v, dict) and "usage" in v}
    out = Path(a.out) if a.out else HERE / "demo" / ("" if fall == "demo_dossier" else fall)
    out.mkdir(parents=True, exist_ok=True)
    (out / "roh_ki_antworten.json").write_text(json.dumps({"form": {k: v for k, v in form.items() if k != "abbildungen"}, "antworten": roh}, ensure_ascii=False), encoding="utf-8")  # Bilder liegen im Projektordner
    (out / "ergebnis.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "ergebnis.html").write_text('<!doctype html><meta charset="utf-8"><title>ZIM-Co-Pilot – Ergebnis</title><body style="background:#fafafa;padding:16px">'
                                       + res["html"] + "</body>", encoding="utf-8")
    if "beraterbericht" in binary:
        (out / "Beraterbericht.docx").write_bytes(base64.b64decode(binary["beraterbericht"]["data"]))
    if "projektakte" in binary:
        (out / "projektakte.json").write_bytes(base64.b64decode(binary["projektakte"]["data"]))
    if "antrag" in binary:
        (out / "Antragsentwurf_Demo.docx").write_bytes(base64.b64decode(binary["antrag"]["data"]))
    c = res["checks"]
    if LS:  # Kennzahlen der Code-Prüfung als Feedback am Lauf -> in LangSmith filter- und vergleichbar
        from langsmith.run_trees import get_cached_client
        get_cached_client().flush()  # Trace erst vollständig senden, dann Feedback anhängen
        ls = Client()
        n = max(c["belege"], 1)
        for key, score in {"belege_ok_anteil": round((c["belege"] - c["belege_mit_befund"]) / n, 3), "zahlen_ohne_beleg": c["zahlen_ohne_beleg"],
                           "offene_stellen": c["offen"], "rueckfragen": c["fragen"], "einreichungsreif": int(res["einreichungsreif"]),
                           "menschlich_pruefen": c["menschlich_pruefen"]}.items():
            for versuch in range(3):
                try:
                    ls.create_feedback(run_id, key=key, score=score, comment="Code-Prüfung (keine KI)")
                    break
                except Exception as e:  # Lauf evtl. noch nicht angekommen
                    if versuch == 2:
                        print("Feedback nicht gesetzt:", key, type(e).__name__)
                    time.sleep(3)
        print("LangSmith-Trace:", f"Projekt '{os.environ['LANGSMITH_PROJECT']}', Run-ID {run_id}")
    print(res["status"], "|", res["foerderfaehigkeit"]["einschaetzung"], "|", json.dumps(c, ensure_ascii=False), "| Laufzeit", res["laufzeit_s"], "s")


if __name__ == "__main__":
    main()
