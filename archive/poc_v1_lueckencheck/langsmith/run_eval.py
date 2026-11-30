"""Evaluation des ZIM-Lückenchecks (Glasbox POC) – mit LangSmith-Tracing.

Was passiert:
  1. Jeder synthetische Steckbrief geht mit GENAU der Anfrage aus n8n/request_template.json an die KI
     (dieselbe wie im n8n-Workflow, geprüft durch n8n/test_parity.js).
  2. Die Antwort läuft durch dieselbe Code-Prüfung wie im Workflow (n8n/checks.js, via node).
  3. Bewertet wird gegen den Lösungsschlüssel data/synthetic/zim_ground_truth.json – durch Code, nicht durch eine KI.

Aufruf:
  python langsmith/run_eval.py                 # 10 Test-Steckbriefe
  python langsmith/run_eval.py --split tuning  # 2 Tuning-Steckbriefe (nur zum Schärfen des Prompts)

Mit LANGSMITH_API_KEY in .env wird jeder Lauf als Trace und als Experiment in LangSmith gespeichert.
Ohne Schlüssel läuft alles lokal; die Ergebnisse stehen dann nur in langsmith/results/.
"""
import argparse
import csv
import json
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

TEMPLATE = json.loads((ROOT / "n8n" / "request_template.json").read_text(encoding="utf-8"))
ANFORDERUNGEN = json.loads((ROOT / "n8n" / "zim_requirements.json").read_text(encoding="utf-8"))["anforderungen"]
PROFILE = json.loads((ROOT / "data" / "synthetic" / "zim_profiles.json").read_text(encoding="utf-8"))["profile"]
TRUTH = json.loads((ROOT / "data" / "synthetic" / "zim_ground_truth.json").read_text(encoding="utf-8"))
IDS = [a["id"] for a in ANFORDERUNGEN]

# Preise in USD pro 1 Mio. Tokens (OpenAI-Preisliste, beim Lauf prüfen und ggf. anpassen)
PREIS_INPUT = float(os.getenv("PREIS_INPUT_USD_PRO_MIO", "0.75"))
PREIS_OUTPUT = float(os.getenv("PREIS_OUTPUT_USD_PRO_MIO", "4.50"))

USE_LANGSMITH = bool(os.getenv("LANGSMITH_API_KEY"))
client = OpenAI()
if USE_LANGSMITH:
    os.environ.setdefault("LANGSMITH_TRACING", "true")
    from langsmith import Client, traceable
    from langsmith.wrappers import wrap_openai
    client = wrap_openai(client)
else:
    def traceable(**_kw):
        return lambda f: f


def profil_als_text(p: dict) -> str:
    out = subprocess.run(
        ["node", "-e", "const {profilAlsText}=require('./n8n/checks.js');let s='';process.stdin.on('data',d=>s+=d);"
                       "process.stdin.on('end',()=>process.stdout.write(profilAlsText(JSON.parse(s))));"],
        input=json.dumps(p, ensure_ascii=False), capture_output=True, text=True, encoding="utf-8", cwd=ROOT, check=True)
    return out.stdout


def code_pruefung(profil: dict, ki: dict) -> dict:
    out = subprocess.run(["node", "langsmith/run_checks.js"],
                         input=json.dumps({"profil": profil, "ki": ki, "anforderungen": ANFORDERUNGEN}, ensure_ascii=False),
                         capture_output=True, text=True, encoding="utf-8", cwd=ROOT, check=True)
    return json.loads(out.stdout)


def nur_profilfelder(p: dict) -> dict:
    return {k: v for k, v in p.items() if k not in ("id", "split")}


@traceable(name="ZIM-Lückencheck", run_type="chain")
def lueckencheck(profil: dict) -> dict:
    """Ziel-Funktion: entspricht den Knoten 2 (KI) und 3 (Prüfung ohne KI) im n8n-Workflow."""
    t0 = time.time()
    resp = client.chat.completions.create(
        model=TEMPLATE["model"],
        reasoning_effort=TEMPLATE["reasoning_effort"],
        messages=[{"role": "system", "content": TEMPLATE["system"]},
                  {"role": "user", "content": profil_als_text(profil)}],
        response_format=TEMPLATE["response_format"],
    )
    dauer = time.time() - t0
    ki = json.loads(resp.choices[0].message.content)
    pruefung = code_pruefung(profil, ki)
    tin, tout = resp.usage.prompt_tokens, resp.usage.completion_tokens
    return {"ki": ki, "pruefung": pruefung, "dauer_s": round(dauer, 1), "tokens_in": tin, "tokens_out": tout,
            "kosten_usd": round(tin / 1e6 * PREIS_INPUT + tout / 1e6 * PREIS_OUTPUT, 5)}


# ---------- Bewertung durch Code ----------
def erlaubt(pid: str) -> dict:
    abw = TRUTH["profile"][pid]["abweichungen"]
    return {i: (abw[i] if isinstance(abw.get(i), list) else [abw.get(i, "erfuellt")]) for i in IDS}


def bewerte(pid: str, out: dict) -> dict:
    soll = erlaubt(pid)
    ist = {a["id"]: a["status"] for a in out["pruefung"]["matrix"]}
    luecken = [i for i in IDS if "erfuellt" not in soll[i]]
    sicher_erfuellt = [i for i in IDS if soll[i] == ["erfuellt"]]
    gefunden = [i for i in luecken if ist.get(i) != "erfuellt"]
    uebersehen = [i for i in luecken if ist.get(i) == "erfuellt"]
    fehlalarme = [i for i in sicher_erfuellt if ist.get(i) != "erfuellt"]
    regeln_soll = {**TRUTH["regel_default"], **TRUTH["profile"][pid].get("regeln", {})}
    regeln_ist = {k["id"]: k["ok"] for k in out["pruefung"]["regeln"]}
    return {
        "profil": pid,
        "zweck": TRUTH["profile"][pid]["zweck"],
        "luecken_soll": len(luecken),
        "luecken_gefunden": len(gefunden),
        "luecken_recall": round(len(gefunden) / len(luecken), 2) if luecken else None,
        "uebersehen": " ".join(uebersehen),
        "fehlalarme": len(fehlalarme),
        "fehlalarm_ids": " ".join(fehlalarme),
        "status_exakt": round(sum(ist.get(i) in soll[i] for i in IDS) / len(IDS), 2),
        "erfundene_zahlen": len(out["pruefung"]["erfundene_zahlen"]),
        "erfundene_zahlen_liste": " ".join(z["zahl"] for z in out["pruefung"]["erfundene_zahlen"]),
        "ungueltige_belege": len(out["pruefung"]["belege_ungueltig"]),
        "fehlende_ids": len(out["pruefung"]["fehlende_ids"]),
        "regeln_korrekt": all(regeln_ist[k] == v for k, v in regeln_soll.items()),
        "abdeckung_prozent": out["pruefung"]["abdeckung_prozent"],
        "dauer_s": out["dauer_s"], "tokens_in": out["tokens_in"], "tokens_out": out["tokens_out"], "kosten_usd": out["kosten_usd"],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test", choices=["test", "tuning"])
    args = ap.parse_args()
    auswahl = [p for p in PROFILE if p["split"] == args.split]
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    resdir = ROOT / "langsmith" / "results"
    resdir.mkdir(parents=True, exist_ok=True)

    zeilen, rohdaten = [], {}
    if USE_LANGSMITH:
        ls = Client()
        dsname = f"glasbox-zim-{args.split}"
        if not ls.has_dataset(dataset_name=dsname):
            ds = ls.create_dataset(dsname, description="Synthetische ZIM-Steckbriefe mit Lösungsschlüssel (Glasbox POC)")
            ls.create_examples(dataset_id=ds.id,
                               inputs=[{"profil_id": p["id"], "profil": nur_profilfelder(p)} for p in auswahl],
                               outputs=[{"profil_id": p["id"]} for p in auswahl])

        def ziel(inputs: dict) -> dict:
            out = lueckencheck(inputs["profil"])
            b = bewerte(inputs["profil_id"], out)
            zeilen.append(b)
            rohdaten[inputs["profil_id"]] = out
            return {**out, "bewertung": b}

        def m(key, fn):
            def ev(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
                return {"key": key, "score": fn(outputs["bewertung"])}
            ev.__name__ = key
            return ev

        ls.evaluate(ziel, data=dsname, max_concurrency=2, experiment_prefix=f"zim-{args.split}-{TEMPLATE['model']}",
                    metadata={"modell": TEMPLATE["model"], "reasoning_effort": TEMPLATE["reasoning_effort"], "split": args.split},
                    evaluators=[m("luecken_recall", lambda b: b["luecken_recall"]),
                                m("fehlalarme", lambda b: b["fehlalarme"]),
                                m("erfundene_zahlen", lambda b: b["erfundene_zahlen"]),
                                m("ungueltige_belege", lambda b: b["ungueltige_belege"]),
                                m("status_exakt", lambda b: b["status_exakt"]),
                                m("regeln_korrekt", lambda b: int(b["regeln_korrekt"]))])
    else:
        print("Hinweis: kein LANGSMITH_API_KEY – Lauf nur lokal.")
        for p in auswahl:
            out = lueckencheck(nur_profilfelder(p))
            rohdaten[p["id"]] = out
            zeilen.append(bewerte(p["id"], out))
            print(p["id"], "fertig", zeilen[-1]["dauer_s"], "s")

    zeilen.sort(key=lambda z: z["profil"])
    with open(resdir / f"eval_{args.split}_{stamp}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(zeilen)
    (resdir / f"outputs_{args.split}_{stamp}.json").write_text(json.dumps(rohdaten, ensure_ascii=False, indent=1), encoding="utf-8")

    soll = sum(z["luecken_soll"] for z in zeilen)
    gef = sum(z["luecken_gefunden"] for z in zeilen)
    basis_fa = sum(sum(1 for i in IDS if erlaubt(z["profil"])[i] == ["erfuellt"]) for z in zeilen)
    summe = {
        "zeitpunkt": stamp, "modell": TEMPLATE["model"], "reasoning_effort": TEMPLATE["reasoning_effort"], "split": args.split, "profile": len(zeilen),
        "luecken_gefunden": f"{gef}/{soll}", "luecken_recall": round(gef / soll, 3) if soll else None,
        "fehlalarme": f"{sum(z['fehlalarme'] for z in zeilen)}/{basis_fa}",
        "erfundene_zahlen_gesamt": sum(z["erfundene_zahlen"] for z in zeilen),
        "ungueltige_belege_gesamt": sum(z["ungueltige_belege"] for z in zeilen),
        "status_exakt_mittel": round(sum(z["status_exakt"] for z in zeilen) / len(zeilen), 3),
        "regeln_korrekt": f"{sum(z['regeln_korrekt'] for z in zeilen)}/{len(zeilen)}",
        "dauer_s_mittel": round(sum(z["dauer_s"] for z in zeilen) / len(zeilen), 1),
        "kosten_usd_gesamt": round(sum(z["kosten_usd"] for z in zeilen), 4),
        "langsmith": USE_LANGSMITH,
    }
    (resdir / f"summary_{args.split}_{stamp}.json").write_text(json.dumps(summe, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summe, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
