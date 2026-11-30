"""Führt den ZIM-Co-Piloten außerhalb von n8n aus – mit GENAU denselben Schritten wie der Workflow.

Die Anfragen und Prüfungen kommen aus copilot_core.js (via node), nur der KI-Aufruf passiert hier.
Mit LANGSMITH_API_KEY in .env wird jede Rolle als eigener Trace-Schritt aufgezeichnet.

  python n8n/run_copilot.py runde1                       # Demo-Dossier -> n8n/demo/runde1.json
  python n8n/run_copilot.py runde2                       # Demo-Kundenantwort -> n8n/demo/runde2.json
  python n8n/run_copilot.py runde1 --dossier pfad.json --out pfad.json
"""
import argparse
import json
import os
import subprocess
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
load_dotenv(ROOT / ".env")

client = OpenAI()
if os.getenv("LANGSMITH_API_KEY"):
    os.environ.setdefault("LANGSMITH_TRACING", "true")
    from langsmith import traceable
    from langsmith.wrappers import wrap_openai
    client = wrap_openai(client)
else:
    def traceable(**_kw):
        return lambda f: f


def core(cmd: str, *args):
    out = subprocess.run(["node", str(HERE / "copilot_cli.js")], input=json.dumps({"cmd": cmd, "args": list(args)}, ensure_ascii=False),
                         capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


ROH = {}  # rohe KI-Antworten je Rolle (für den Paritätstest mit n8n)


def ki(rolle: str, request: dict) -> dict:
    @traceable(name=rolle, run_type="llm")
    def _call(req):
        t0 = time.time()
        r = client.chat.completions.create(**req)
        d = r.model_dump()
        d["_dauer_s"] = round(time.time() - t0, 1)
        return d
    resp = _call(request)
    ROH[rolle] = resp
    print(f"  {rolle}: {resp['_dauer_s']} s, {resp['usage']['prompt_tokens']} in / {resp['usage']['completion_tokens']} out")
    return resp


@traceable(name="Runde 1: Erstentwurf", run_type="chain")
def runde1(eingabe: dict) -> dict:
    s1 = core("schritt1", eingabe)
    r1 = ki("1 Redakteur", s1["request"])
    s2 = core("schritt2", s1["state"], r1)
    r2 = ki("2 Fachlicher Prüfer", s2["request"])
    s3 = core("schritt3", s2["state"], r2)
    r3 = ki("3 Rückfragen-Agent", s3["request"])
    return core("schritt4", s3["state"], r3)


@traceable(name="Runde 2: Überarbeitung", run_type="chain")
def runde2(entwurf: dict, antwort: dict) -> dict:
    u1 = core("ueberarbeiten1", {"entwurf": entwurf, "antwort": antwort})
    r = ki("4 Überarbeiter", u1["request"])
    return core("ueberarbeiten2", u1["state"], r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runde", choices=["runde1", "runde2"])
    ap.add_argument("--dossier", default=str(HERE / "knowledge" / "projektwissen" / "demo_dossier.json"))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    dossier = json.loads(Path(a.dossier).read_text(encoding="utf-8"))
    (HERE / "demo").mkdir(exist_ok=True)
    if a.runde == "runde1":
        eingabe = {k: dossier[k] for k in ("stammdaten", "notizen", "unterlagen") if k in dossier}
        t0 = time.time()
        res = runde1(eingabe)
        res["laufzeit_s"] = round(time.time() - t0, 1)
        out = Path(a.out or HERE / "demo" / "runde1.json")
    else:
        entwurf = json.loads((HERE / "demo" / "runde1.json").read_text(encoding="utf-8"))
        r2 = dossier["demo_runde2"]
        # Die Demo-Antwort beantwortet die Frage zur Fehlalarmquote; passende Frage-ID im Entwurf suchen.
        frage = next((f for f in entwurf["fragen"] if "fehlalarm" in f["frage"].lower() and "ursache" in f["frage"].lower() and "kamera" in f["frage"].lower()),
                     next((f for f in entwurf["fragen"] if "fehlalarm" in f["frage"].lower() and "ursache" in f["frage"].lower() and f["adressat"].startswith("Kunde")),
                          next((f for f in entwurf["fragen"] if "fehlalarm" in f["frage"].lower()), entwurf["fragen"][0])))
        antwort = {"frage_id": frage["id"], "frage": frage["frage"], "text": r2["antwort"]}
        t0 = time.time()
        res = runde2(entwurf, antwort)
        res["antwort"] = antwort
        res["laufzeit_s"] = round(time.time() - t0, 1)
        out = Path(a.out or HERE / "demo" / "runde2.json")
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.out is None:
        (HERE / "demo" / f"roh_{a.runde}.json").write_text(json.dumps({"eingabe": eingabe if a.runde == "runde1" else {"entwurf": entwurf, "antwort": antwort}, "antworten": ROH}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("gespeichert:", out)
    if "checks" in res:
        print(json.dumps(res["checks"], ensure_ascii=False))


if __name__ == "__main__":
    main()
