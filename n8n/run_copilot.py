"""Führt den n8n-PoC außerhalb von n8n aus – mit der Logik AUS workflow.json (via n8n_sim.js).

Nur der KI-Aufruf passiert hier. Mit LANGSMITH_API_KEY in .env wird jeder Lauf als nachvollziehbarer Trace
in LangSmith aufgezeichnet ("Glasbox statt Blackbox"):

  ZIM-Co-Pilot (Lauf)                       <- Metadaten: Fall, Modell je Agent, Version; Kennzahlen als Feedback
   ├─ 0a Kundendaten (Project Knowledge)    <- was der Kunde geliefert hat (M, N1, U1)
   ├─ 0b ZIM Knowledge Base (Program Kn.)   <- welche öffentlichen Quellen/Regeln die KI bekommt
   ├─ 1 Analyst → 1b Research → 1c Strategy -> Writer → Reviewer → Editor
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
client = OpenAI()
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
ROLLEN = [("KI 1 · Analyst", "analyst", "1 Analyst & Gap Analysis", ["zim_rules", "zim_application_schema", "evidence_policy"], []),
          ("KI 1b · Research", "research", "1b Research (Gate B)", ["research_sources", "evidence_policy"], ["Analyse"]),
          ("KI 1c · Strategy", "strategy", "1c Strategy (Gate A)", ["zim_reviewer_criteria", "zim_rules", "evidence_policy"], ["Analyse", "Research"]),
          ("KI 2 · Writer", "writer", "2 Writer", ["zim_application_schema", "zim_rules", "evidence_policy"], ["Analyse", "Research", "Strategy"]),
          ("KI 3 · Reviewer", "reviewer", "3 Reviewer", ["zim_reviewer_criteria", "zim_rules"], ["Entwurf", "Strategy"]),
          ("KI 4 · Editor", "editor", "4 Editor", ["zim_application_schema", "evidence_policy"], ["Entwurf", "Gutachten", "Strategy"])]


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


def agent(knoten, rolle, titel, kb_teile, vorgaenger, form, antworten):
    @traceable(name=titel, run_type="chain", metadata={"modell": CFG[rolle]["model"], "reasoning_effort": CFG[rolle]["reasoning_effort"]})
    def _agent(liest):
        t0 = time.time()
        r = client.chat.completions.create(**sim(cmd=knoten, form=form, antworten=antworten)).model_dump()
        print(f"  {titel}: {time.time() - t0:.0f} s, {r['usage']['prompt_tokens']} in / {r['usage']['completion_tokens']} out")
        return {"ergebnis": json.loads(r["choices"][0]["message"]["content"]), "_roh": r}
    out = _agent({"agent": titel, "program_knowledge": kb_teile, "project_knowledge": ["M Stammdaten", "N1 Gesprächsnotizen", "U1 Unterlagen"], "von_vorgaengern": vorgaenger})
    return out["_roh"]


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
    pr = belegpruefung(form, antworten)
    return pr["_item"]["json"]["status"], pr["_item"], antworten


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--planung", help="optional: JSON mit Projektplanung (z. B. knowledge/projektwissen/fall_b_faserkreis_planung.json)")
    ap.add_argument("--fall", default=str(HERE / "knowledge" / "projektwissen" / "demo_dossier.json"))
    a = ap.parse_args()
    d = json.loads(Path(a.fall).read_text(encoding="utf-8"))
    form = {k: v for k, v in d["stammdaten"].items() if k != "projekttyp"}
    form["notizen"] = d["notizen"]
    form["vorhandene_unterlagen"] = d.get("vorhandene_unterlagen", [])
    form["unterlagen"] = "\n\n".join(u["titel"] + "\n" + u["text"] for u in d.get("unterlagen", []))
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
    extra = {"langsmith_extra": {"run_id": run_id, "metadata": {"fall": fall, "version": "PoC v4.2", "modelle": CFG}, "tags": ["glasbox", "zim", "expert-backed", fall]}} if LS else {}
    _, item, roh = lauf(form, fall, **extra)
    res, binary = item["json"], item.get("binary", {})
    res["laufzeit_s"] = round(time.time() - t0)
    res["usage"] = {k: v["usage"] for k, v in roh.items()}
    out = HERE / "demo" / ("" if fall == "demo_dossier" else fall)
    out.mkdir(parents=True, exist_ok=True)
    (out / "roh_ki_antworten.json").write_text(json.dumps({"form": form, "antworten": roh}, ensure_ascii=False), encoding="utf-8")
    (out / "ergebnis.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "ergebnis.html").write_text('<!doctype html><meta charset="utf-8"><title>ZIM-Co-Pilot – Ergebnis</title><body style="background:#fafafa;padding:16px">'
                                       + res["html"] + "</body>", encoding="utf-8")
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
