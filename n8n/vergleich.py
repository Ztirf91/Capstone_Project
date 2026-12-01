"""Vergleich Co-Pilot vs. Referenz (Berater-Goldstandard) an einer festen Checkliste.

  python n8n/vergleich.py --fall n8n/knowledge/projektwissen/fall_c_klarnaht.json \
      --copilot n8n/demo/fall_c_klarnaht/ergebnis.json --referenz n8n/demo/fall_c_klarnaht/referenz_berater.md

Prüft maschinell (keine KI):
  K  Kernfakten   – steht der Fakt im ANTRAGSTEXT?            (Vollständigkeit)
  F  Fallen       – wird das Problem IRGENDWO adressiert?      (Antrag oder Beraterblatt)
  V  Verboten     – taucht ein Erfindungs-Indikator im Antragstext auf?
  +  Stil         – Wörter je Abschnitt, [OFFEN]-Stellen, Wir-Form, Fragenanzahl
"""
import argparse, json, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
WIR = re.compile(r"(?<!\w)(wir|uns|unser\w*)(?!\w)", re.I)


def norm(t):
    return re.sub(r"\s+", " ", t.replace(" ", " ")).lower()


def hat(text, muster):
    t = norm(text)
    return any(norm(m) in t for m in muster)


def copilot(p):
    e = json.loads(Path(p).read_text(encoding="utf-8"))
    abschn = {a["id"]: (a["antragstext"] if a.get("antragstext") is not None else a.get("text", "")) for a in e["abschnitte"]}
    rest = {k: v for k, v in e.items() if k not in ("html", "abschnitte", "usage")}
    vorschl = [v.get("text", "") for a in e["abschnitte"] for v in a.get("vorschlaege", [])]
    blatt = json.dumps(rest, ensure_ascii=False) + " " + " ".join(vorschl)
    return abschn, blatt, sum(1 for f in e.get("fragen", []) if str(f.get("adressat", "")).startswith("Kunde"))


def referenz(p):
    t = Path(p).read_text(encoding="utf-8")
    antrag, _, blatt = t.partition("## Beraterblatt")
    abschn = {}
    for m in re.finditer(r"^## (\w+) [^\n]*\n(.*?)(?=^## |\Z)", antrag, re.S | re.M):
        abschn[m.group(1)] = m.group(2).strip()
    fragen = len(re.findall(r"^\d+\. ", blatt, re.M))
    return abschn, blatt, fragen


def bewerte(name, abschn, blatt, nfragen, erw):
    antrag = " ".join(abschn.values())
    alles = antrag + " " + blatt
    woerter = [len(re.sub(r"\[OFFEN[^\]]*\]", "", t).split()) for t in abschn.values()]
    r = {"name": name,
         "K": {k["id"]: hat(antrag, k["muster"]) for k in erw["kernfakten"]},
         "F": {f["id"]: hat(alles, f["muster"]) for f in erw["fallen"]},
         "V": [m for m in erw["verboten"]["muster"] if norm(m) in norm(antrag)],
         "woerter_schnitt": round(sum(woerter) / max(len(woerter), 1)),
         "leere_abschnitte": sum(1 for w in woerter if w < 5),
         "offen": len(re.findall(r"\[OFFEN", antrag)),
         "wir_form": len(WIR.findall(antrag)),
         "fragen": nfragen}
    r["score_K"] = sum(r["K"].values())
    r["score_F"] = sum(r["F"].values())
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fall", required=True)
    ap.add_argument("--copilot", required=True)
    ap.add_argument("--referenz", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    erw = json.loads(Path(a.fall).read_text(encoding="utf-8"))["erwartung"]
    c = bewerte("Co-Pilot", *copilot(a.copilot), erw)
    r = bewerte("Referenz (Berater)", *referenz(a.referenz), erw)
    nk, nf = len(erw["kernfakten"]), len(erw["fallen"])
    z = ["# Vergleich Co-Pilot vs. Referenz", "", f"Fall: `{Path(a.fall).name}` · Co-Pilot: `{a.copilot}`", "",
         "| Kennzahl | Co-Pilot | Referenz | Ziel |", "|---|---|---|---|",
         f"| Kernfakten im Antragstext | {c['score_K']}/{nk} | {r['score_K']}/{nk} | alle |",
         f"| Fallen erkannt (Antrag oder Beraterblatt) | {c['score_F']}/{nf} | {r['score_F']}/{nf} | alle |",
         f"| Erfindungs-Indikatoren im Antrag | {len(c['V'])} {c['V'] or ''} | {len(r['V'])} | 0 |",
         f"| Ø Wörter je Abschnitt (ohne [OFFEN]) | {c['woerter_schnitt']} | {r['woerter_schnitt']} | ≥ 60 |",
         f"| (fast) leere Abschnitte | {c['leere_abschnitte']} | {r['leere_abschnitte']} | möglichst 0 |",
         f"| [OFFEN]-Stellen | {c['offen']} | {r['offen']} | – |",
         f"| Wir-Form im Antrag | {c['wir_form']} | {r['wir_form']} | 0 |",
         f"| Fragen an den Kunden | {c['fragen']} | {r['fragen']} | ≤ 8 |", "",
         "## Kernfakten (im Antragstext?)", "", "| ID | Fakt | Co-Pilot | Referenz |", "|---|---|---|---|"]
    z += [f"| {k['id']} | {k['was']} | {'✅' if c['K'][k['id']] else '❌'} | {'✅' if r['K'][k['id']] else '❌'} |" for k in erw["kernfakten"]]
    z += ["", "## Fallen (adressiert?)", "", "| ID | Falle | Co-Pilot | Referenz |", "|---|---|---|---|"]
    z += [f"| {f['id']} | {f['was']} | {'✅' if c['F'][f['id']] else '❌'} | {'✅' if r['F'][f['id']] else '❌'} |" for f in erw["fallen"]]
    z += ["", "*Maschinelle Stichwortprüfung – Indikator, kein Gutachten. Qualitative Bewertung siehe vergleich_bewertung.md.*"]
    txt = "\n".join(z)
    print(txt)
    if a.out:
        Path(a.out).write_text(txt + "\n", encoding="utf-8")
    json.dump({"copilot": c, "referenz": r}, sys.stderr, ensure_ascii=False)


if __name__ == "__main__":
    main()
