"""Kennzahlen je Stufe und Fall (Mittelwert und Spanne über die Läufe) – keine KI, nur Zählen.

  python n8n/messung/kennzahlen.py            # alle Stufen → messung/kennzahlen.md + kennzahlen.json
Spätere Stufen ergänzen Felder (z. B. Herkunft je Satz); fehlende Felder erscheinen als '–'.
"""
import json
import re
import statistics
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
NOTE = {"stark": 3, "ausreichend": 2, "schwach": 1}
FF = {"voraussichtlich förderfähig": 3, "unklar": 2, "kritisch": 1}


def woerter(t):
    return len(re.sub(r"\[OFFEN[^\]]*\]", " ", t or "").split())


def lauf_kennzahlen(e):
    ab = e["abschnitte"]
    txt = {a["id"]: (a.get("antragstext") if a.get("antragstext") is not None else a.get("text", "")) for a in ab}
    teil = lambda t: [woerter(txt[a["id"]]) for a in ab if a["teil"] == t]
    c = e["checks"]
    noten = [NOTE.get(b["note"], 0) for b in e.get("bewertung", [])]
    k = {
        "woerter_gesamt": sum(woerter(t) for t in txt.values()),
        "woerter_A_schnitt": statistics.mean(teil("A")) if teil("A") else 0,
        "woerter_B_schnitt": statistics.mean(teil("B")) if teil("B") else 0,
        "woerter_C": sum(teil("C")),
        "abschnitte_unter_40_woerter": sum(1 for t in txt.values() if woerter(t) < 40),
        "offen": len(re.findall(r"\[OFFEN", " ".join(txt.values()))),
        "belege": c.get("belege"), "belege_mit_befund": c.get("belege_mit_befund"),
        "saetze_gesperrt": c.get("saetze_gesperrt"), "zahlen_ohne_beleg": c.get("zahlen_ohne_beleg"),
        "kundenfragen": sum(1 for f in e.get("fragen", []) if str(f.get("adressat", "")).startswith("Kunde")),
        "vorschlaege_blatt": sum(len(a.get("vorschlaege", [])) for a in ab),
        "reviewer_schnitt": statistics.mean(noten) if noten else 0,
        "reviewer_schwach": sum(1 for n in noten if n == 1),
        "foerderfaehigkeit": FF.get(e.get("foerderfaehigkeit", {}).get("einschaetzung"), 0),
        "laufzeit_s": e.get("laufzeit_s"),
        "tokens_out": sum(v.get("completion_tokens", v.get("output_tokens", 0)) or 0 for v in (e.get("usage") or {}).values()),
    }
    # ab Stufe 1 (Herkunftsmodell) – vorher nicht vorhanden
    for feld in ("beschriftung_korrigiert", "ueberarbeitung_verworfen", "literatur_kandidaten", "saetze_mit_kandidat_quelle", "rechnungen", "rechnungen_im_text", "herkunft_kunde", "herkunft_quelle", "herkunft_ableitung", "herkunft_erklaerung", "saetze_ohne_herkunft", "zur_bestaetigung", "annahmen_blatt",
                 "quellen_nicht_im_register", "abweichung_projekt", "floskeln"):
        if feld in c:
            k[feld] = c[feld]
    return k


def zusammenfassen(werte):
    v = [x for x in werte if isinstance(x, (int, float))]
    if not v:
        return "–"
    m = statistics.mean(v)
    f = (lambda x: f"{x:.1f}" if abs(x - round(x)) > 1e-9 else str(int(round(x))))
    return f(m) if min(v) == max(v) else f"{f(m)} ({f(min(v))}–{f(max(v))})"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    daten = {}
    for stufe in sorted(p for p in HIER.iterdir() if p.is_dir()):
        for fall in sorted(p for p in stufe.iterdir() if p.is_dir()):
            laeufe = [json.loads((l / "ergebnis.json").read_text(encoding="utf-8")) for l in sorted(fall.glob("lauf*")) if (l / "ergebnis.json").exists()]
            if laeufe:
                daten.setdefault(stufe.name, {})[fall.name] = [lauf_kennzahlen(e) for e in laeufe]
    (HIER / "kennzahlen.json").write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")
    z = ["# Messung je Stufe", "", "Mittelwert (Spanne über die Läufe). Reviewer: 1 = schwach, 2 = ausreichend, 3 = stark. Förderfähigkeit: 1 = kritisch, 2 = unklar, 3 = voraussichtlich förderfähig.", ""]
    for stufe, faelle in daten.items():
        felder = list(dict.fromkeys(k for laeufe in faelle.values() for l in laeufe for k in l))
        z += [f"## {stufe}", "", "| Kennzahl | " + " | ".join(f"{f} (n={len(l)})" for f, l in faelle.items()) + " |", "|---|" + "---|" * len(faelle)]
        z += [f"| {k} | " + " | ".join(zusammenfassen([l.get(k) for l in laeufe]) for laeufe in faelle.values()) + " |" for k in felder]
        z.append("")
    (HIER / "kennzahlen.md").write_text("\n".join(z), encoding="utf-8")
    print("\n".join(z))


if __name__ == "__main__":
    main()
