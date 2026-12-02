"""Tests Standort → Kreis → ZIM-Regionalstatus.  Aufruf: python n8n/app/test_foerdergebiet.py  (Exit-Code 1 bei Fehlschlag)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foerdergebiet as fg

ERG = []


def test(id_, titel, fn):
    try:
        r = fn()
        ERG.append((id_, titel, r is True, "" if r is True else str(r)))
    except Exception as e:  # noqa: BLE001
        ERG.append((id_, titel, False, "Exception: " + repr(e)))


def eq(a, b, was):
    return True if a == b else f"{was}: erwartet {b!r}, erhalten {a!r}"


def alle(*xs):
    return next((x for x in xs if x is not True), True)


# Eine PLZ, die laut Datensatz in mehreren Kreisen liegt (wird aus den Daten gewählt, damit der Test datenunabhängig bleibt)
MEHR = next(p for p, v in fg._plz().items() if len(v) > 1)

test("P1", "PLZ mit führender Null als String (07407 Rudolstadt) → Saalfeld-Rudolstadt, ja", lambda: (lambda r: alle(
    eq(r["status"], "eindeutig", "Status"), eq(r["kreis"], "16073", "Kreis"), eq(r["zim_region"], "ja", "Region")))(fg.standort_pruefen("07407", "Rudolstadt", stichtag="2027-02-01")))
test("P2", "PLZ als Zahl ohne führende Null (7407) wird zu 07407 ergänzt", lambda: eq(fg.plz_normalisieren(7407), "07407", "PLZ"))
test("P3", "Mehrere Orte mit derselben PLZ im selben Kreis → eindeutig (07407: mehrere Orte, alle 16073)", lambda: (lambda r: alle(
    eq(r["status"], "eindeutig", "Status"), eq(len(r["kandidaten"][0]["orte"]) > 1, True, "mehrere Orte")))(fg.plz_aufloesen("07407")))
test("P4", f"PLZ in verschiedenen Kreisen ({MEHR}) → mehrdeutig, Gemeindeauswahl angeboten", lambda: (lambda r: alle(
    eq(r["status"], "mehrdeutig", "Status"), eq(r["zim_region"], "ungeklärt", "Region"), eq(len(r["kandidaten"]) > 1, True, "Kandidaten"),
    eq(len(fg.gemeinden_suchen("", kreise={c["kreis"] for c in r["kandidaten"]})) > 1, True, "Gemeinden zur Auswahl")))(fg.standort_pruefen(MEHR)))
test("P5", "Kein Treffer (00000) → Fallback über amtliche Gemeinde (Rudolstadt) → 16073, ja", lambda: (lambda r, g: alle(
    eq(r["status"], "kein_treffer", "Status"), eq(g[0]["kreis"], "16073", "Gemeinde-Kreis"),
    eq(fg.standort_pruefen(ags=g[0]["ags"], stichtag="2027-02-01")["zim_region"], "ja", "Region über Gemeinde")))(
    fg.standort_pruefen("00000"), fg.gemeinden_suchen("Rudolstadt")))
test("P6", "Ungültige PLZ (12ab5) → ungültig", lambda: eq(fg.standort_pruefen("12ab5")["status"], "ungueltig", "Status"))
test("R1", "Kreis teilweise GRW (Berlin 11000) → ja", lambda: eq(fg.zim_status("11000", "2027-02-01")["zim_region"], "ja", "Berlin"))
test("R2", "Kreis außerhalb der Kulisse (München 09162) → nein mit Fundstelle", lambda: (lambda r: alle(
    eq(r["zim_region"], "nein", "Region"), eq("nicht genannt" in r["fundstelle"], True, "Fundstelle")))(fg.zim_status("09162", "2027-02-01")))
test("R3", "Eisenach (aufgelöst) → über Wartburgkreis ja, Gebietsänderung dokumentiert", lambda: (lambda r: alle(
    eq(r["zim_region"], "ja", "Region"), eq("Eisenach" in r["fundstelle"], True, "Fundstelle")))(fg.zim_status("16063", "2027-02-01")))
test("R4", "Stichtag nach Ablauf der Kulisse (2028-01-02) → ungeklärt", lambda: eq(fg.zim_status("16073", "2028-01-02")["zim_region"], "ungeklärt", "abgelaufen"))
test("R5", "Unbekannter Kreisschlüssel → ungeklärt", lambda: eq(fg.zim_status("99999", "2027-02-01")["zim_region"], "ungeklärt", "fehlt"))
test("R6", "Ergebnis trägt Quelle, Datenstand und Gültigkeit", lambda: (lambda r: alle(
    eq(bool(r["quelle"]), True, "Quelle"), eq(r["datenstand"], "30.06.2026", "Datenstand"), eq(r["gueltig_bis"], "2027-12-31", "bis")))(fg.zim_status("16073", "2027-02-01")))
test("R7", "Vollständigkeit: alle 401 Kreise haben einen Status ja/nein", lambda: eq(sorted({k["zim_region"] for k in fg._kreise()["kreise"].values()}), ["ja", "nein"], "Status"))

test("B1", "Eindeutige PLZ 07407 + Ort Rudolstadt → amtliche Gemeinde Rudolstadt als erster Vorschlag, alle im Kreis 16073", lambda: (lambda g: alle(
    eq(g[0]["name"].split(",")[0], "Rudolstadt", "Vorschlag"), eq({x["kreis"] for x in g}, {"16073"}, "Kreis")))(fg.gemeinden_zur_plz("07407", "Rudolstadt")))
test("B2", "Unbestätigter Standort ändert den Satz nicht (als_grw → None), bestätigter schon", lambda: alle(
    eq(fg.als_grw({"zim_region": "ja", "bestaetigt": False}), None, "unbestätigt"), eq(fg.als_grw({"zim_region": "ja", "bestaetigt": True}), True, "ja"),
    eq(fg.als_grw({"zim_region": "nein", "bestaetigt": True}), False, "nein"), eq(fg.als_grw({"zim_region": "ungeklärt", "bestaetigt": True}), None, "ungeklärt")))
test("B3", "Mehrdeutige PLZ liefert keinen Gemeindevorschlag (→ Auswahl statt Bestätigung)", lambda: eq(fg.gemeinden_zur_plz(MEHR), [], "Vorschlag"))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for i, t, ok, d in ERG:
        print(("BESTANDEN " if ok else "FEHLER    ") + f"{i} {t}" + ("" if ok else f"  → {d}"))
    n = sum(1 for e in ERG if e[2])
    print(f"\n{n}/{len(ERG)} bestanden")
    sys.exit(0 if n == len(ERG) else 1)
