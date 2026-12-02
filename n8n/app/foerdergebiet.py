"""Standort → Kreis → ZIM-Regionalstatus (strukturschwache Region nach ZIM-RL 2025, A5.2.1 Fn. 68).

Daten: n8n/daten/foerdergebiet/ (erzeugt von import_foerdergebiet.py – Quellen und Abgleich siehe import_bericht.md).
Weg 1: PLZ (+ Ort) → Kreisschlüssel. Eindeutig, wenn alle passenden Orte im selben Kreis liegen.
Weg 2 (Fallback, immer möglich): Auswahl der amtlichen Gemeinde (Destatis) → Kreisschlüssel.
Der Regionalstatus gilt nur im Gültigkeitszeitraum der Kulisse; außerhalb oder ohne Kreisdatensatz: „ungeklärt“.
"""
import datetime as dt
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

DATEN = Path(__file__).resolve().parent.parent / "daten" / "foerdergebiet"


@lru_cache(maxsize=1)
def _kreise():
    return json.loads((DATEN / "kreise_zim.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _plz():
    return json.loads((DATEN / "plz_kreis.json").read_text(encoding="utf-8"))["plz"]


@lru_cache(maxsize=1)
def _gemeinden():
    return json.loads((DATEN / "gemeinden.json").read_text(encoding="utf-8"))["gemeinden"]


def _n(s):
    s = unicodedata.normalize("NFKC", str(s or "")).lower().replace("ß", "ss")
    s = re.sub(r",.*$", "", s)  # "Rudolstadt, Stadt" → "rudolstadt"
    return re.sub(r"[^a-z0-9äöü]+", "", s)


def plz_normalisieren(plz):
    """PLZ als fünfstelliger String; Zahlen mit verlorener führender Null (7407) werden ergänzt."""
    s = re.sub(r"\s", "", str(plz or ""))
    if re.fullmatch(r"\d{4}", s):
        s = "0" + s
    return s if re.fullmatch(r"\d{5}", s) else None


def kreis_info(kreis):
    return _kreise()["kreise"].get(str(kreis or "").zfill(5))


def gemeinden_suchen(text, kreise=None, limit=30):
    """Amtliche Gemeinden (Destatis) nach Name, optional nur in bestimmten Kreisen. Ergebnis: [{ags, name, kreis, kreis_name, land}]."""
    t = _n(text)
    out = []
    for ags, name, kreis in _gemeinden():
        if kreise and kreis not in kreise:
            continue
        if t and t not in _n(name):
            continue
        k = kreis_info(kreis) or {}
        out.append({"ags": ags, "name": name, "kreis": kreis, "kreis_name": k.get("name", ""), "land": k.get("land", "")})
        if len(out) >= limit and not kreise:
            break
    out.sort(key=lambda g: (not _n(g["name"]).startswith(t), g["name"]))
    return out[:limit] if not kreise else out


def plz_aufloesen(plz, ort=""):
    """→ {status: eindeutig | mehrdeutig | kein_treffer | ungueltig, plz, kreis?, kandidaten: [{kreis, kreis_name, orte}]}"""
    p = plz_normalisieren(plz)
    if not p:
        return {"status": "ungueltig", "plz": str(plz or ""), "kandidaten": [], "hinweis": "PLZ muss fünfstellig sein"}
    treffer = _plz().get(p)
    if not treffer:
        return {"status": "kein_treffer", "plz": p, "kandidaten": [], "hinweis": "PLZ nicht im Datensatz – bitte amtliche Gemeinde auswählen"}
    kandidaten = [{"kreis": k, "kreis_name": (kreis_info(k) or {}).get("name", k), "orte": o} for k, o in treffer.items()]
    if ort and len(kandidaten) > 1:  # Ort grenzt ein, wenn er eindeutig passt
        on = _n(ort)
        passend = [c for c in kandidaten if any(_n(x) == on or _n(x).startswith(on) or on.startswith(_n(x)) for x in c["orte"])]
        if passend:
            kandidaten = passend
    if len(kandidaten) == 1:
        return {"status": "eindeutig", "plz": p, "kreis": kandidaten[0]["kreis"], "kandidaten": kandidaten}
    return {"status": "mehrdeutig", "plz": p, "kandidaten": kandidaten, "hinweis": "PLZ liegt in mehreren Kreisen – bitte amtliche Gemeinde auswählen"}


def zim_status(kreis, stichtag=None):
    """Regionalstatus eines Kreises zum Stichtag: ja | nein | ungeklärt – mit Quelle, Fundstelle, Datenstand, Gültigkeit."""
    st = str(stichtag or dt.date.today().isoformat())[:10]
    k = kreis_info(kreis)
    if not k:
        return {"zim_region": "ungeklärt", "grund": f"Kreisschlüssel {kreis} nicht im Datensatz", "kreis": kreis, "stichtag": st}
    basis = {"kreis": k["kreis"], "kreis_name": k["name"], "kreis_art": k["art"], "land": k["land"], "quelle": k["quelle"], "fundstelle": k["fundstelle"],
             "datenstand": k["datenstand_gebiet"], "gueltig_von": k["gueltig_von"], "gueltig_bis": k["gueltig_bis"], "stichtag": st}
    if not (k["gueltig_von"] <= st <= k["gueltig_bis"]):
        return {**basis, "zim_region": "ungeklärt", "grund": f"Fördergebietskulisse gilt {k['gueltig_von']} bis {k['gueltig_bis']}; für den Stichtag {st} liegt kein Folgedatensatz vor"}
    return {**basis, "zim_region": k["zim_region"], "grund": ""}


def standort_pruefen(plz="", ort="", ags=None, stichtag=None):
    """Gesamtprüfung. ags (amtliche Gemeinde) hat Vorrang vor PLZ/Ort.
    → {weg, status, kreis?, zim_region, ..., kandidaten (bei Mehrdeutigkeit), gemeinde?}"""
    if ags:
        g = next((x for x in _gemeinden() if x[0] == str(ags)), None)
        if not g:
            return {"weg": "Gemeinde", "status": "ungueltig", "zim_region": "ungeklärt", "grund": f"Gemeindeschlüssel {ags} unbekannt", "kandidaten": []}
        return {"weg": "Gemeinde", "status": "eindeutig", "gemeinde": g[1], "ags": g[0], "plz": plz_normalisieren(plz) or "", "ort": ort, **zim_status(g[2], stichtag), "kandidaten": []}
    r = plz_aufloesen(plz, ort)
    if r["status"] != "eindeutig":
        return {"weg": "PLZ", "status": r["status"], "plz": r["plz"], "ort": ort, "zim_region": "ungeklärt", "grund": r.get("hinweis", ""), "kandidaten": r["kandidaten"]}
    return {"weg": "PLZ", "status": "eindeutig", "plz": r["plz"], "ort": ort, **zim_status(r["kreis"], stichtag), "kandidaten": r["kandidaten"]}


def gemeinden_zur_plz(plz, ort="", kreis=None):
    """Amtliche Gemeinden, die zu einem eindeutigen PLZ-Treffer passen – zur Bestätigung durch den Berater.
    Reihenfolge: Name = eingegebener Ort, dann Orte des PLZ-Datensatzes, dann übrige Gemeinden des Kreises."""
    p = plz_normalisieren(plz)
    treffer = _plz().get(p or "", {})
    kreis = kreis or (next(iter(treffer)) if len(treffer) == 1 else None)
    if not kreis:
        return []
    orte = {_n(o) for o in treffer.get(kreis, [])}
    on = _n(ort)
    alle = gemeinden_suchen("", kreise={kreis})
    rang = lambda g: (0 if on and _n(g["name"]) == on else 1 if _n(g["name"]) in orte else 2, g["name"])
    return sorted(alle, key=rang)


def als_grw(standort):
    """Für die Planungslogik: True / False / None. Nur ein vom Berater bestätigter Standort (amtliche Gemeinde) zählt."""
    s = standort or {}
    if not s.get("bestaetigt"):
        return None
    z = s.get("zim_region")
    return True if z == "ja" else False if z == "nein" else None


def meta():
    return _kreise()["meta"]
