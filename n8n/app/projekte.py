"""Datenschicht der Berater-App: Projekte, Treffen/Läufe, Entscheidungen des Beraters, Planung.

Ablage (lokal, nicht im Repository): n8n/app_daten/projekte/<kuerzel>/
  projekt.json        Stammdaten, Abgabefrist
  akte.json           Projektakte (Stand nach dem letzten Lauf)
  planung.json        Projektplanung (Arbeitspakete, Personal, Kosten)
  entscheidungen.json Entscheidungen seit dem letzten Lauf (Vorschläge, Quellen, Hinweise)
  laeufe/<nr>/        ein Ordner je Treffen: ergebnis.json, Antrag, Beraterbericht, Protokoll
"""
import datetime as dt
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

N8N = Path(__file__).resolve().parent.parent
DATEN = N8N / "app_daten" / "projekte"
SCHRITTE = ["1 Analyst", "1a Websuche", "1a Recherche", "1b Strategy", "2a Technischer Fachexperte", "2b Marktanalyst", "2c Nachrecherche", "3 Reviewer", "4 Editor"]
SCHRITT_NAMEN = ["Analyse", "Websuche", "Recherche", "Strategie", "Fachexperte (Technik)", "Marktanalyst", "Nachrecherche", "Gutachter", "Überarbeiter"]


def _lies(p, standard=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return standard


def _schreib(p, daten):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")


def schluessel(text):
    return hashlib.sha1(str(text).encode("utf-8")).hexdigest()[:12]


def kuerzel_aus(firma):
    k = re.sub(r"[^a-z0-9]+", "-", firma.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")).strip("-")
    return k[:40] or "projekt"


# ---------------- Projekte ----------------
def projekte():
    DATEN.mkdir(parents=True, exist_ok=True)
    return sorted([p.name for p in DATEN.iterdir() if (p / "projekt.json").exists()])


def ordner(k):
    return DATEN / k


def projekt(k):
    return _lies(ordner(k) / "projekt.json", {})


def speichere_projekt(k, daten):
    _schreib(ordner(k) / "projekt.json", daten)


ANTRAGSARTEN = {"zim_einzelprojekt": "ZIM-Einzelprojekt"}  # erweiterbar (z. B. ZIM-Kooperationsprojekt, weitere Programme)


def antragsart_name(p):
    return ANTRAGSARTEN.get((p or {}).get("antragsart") or "zim_einzelprojekt", (p or {}).get("antragsart") or "ZIM-Einzelprojekt")


def neues_projekt(stammdaten, frist, antragsart="zim_einzelprojekt"):
    k = kuerzel_aus(stammdaten.get("firma", "projekt"))
    while (ordner(k) / "projekt.json").exists():
        k += "-2"
    speichere_projekt(k, {"stammdaten": stammdaten, "abgabefrist": frist, "antragsart": antragsart, "angelegt": dt.date.today().isoformat()})
    return k


def akte(k):
    return _lies(ordner(k) / "akte.json")


def laeufe(k):
    d = ordner(k) / "laeufe"
    return sorted([int(p.name) for p in d.iterdir() if p.is_dir() and (p / "ergebnis.json").exists()]) if d.exists() else []


def ergebnis(k, nr=None):
    l = laeufe(k)
    if not l:
        return None
    nr = nr or l[-1]
    return _lies(ordner(k) / "laeufe" / str(nr) / "ergebnis.json")


def mail_entwuerfe(p, offene, firma=""):
    """Fragen je Ansprechpartner bündeln (nach Zuständigkeit) und als Mail-Entwurf formulieren. Versand macht der Berater selbst."""
    kontakte = [x for x in (p.get("kontakte") or []) if (x.get("name") or "").strip()]
    def bereich(q):
        a = str(q.get("adressat", "")).replace("Kunde:", "").strip().lower()
        return "Entwicklung/Technik" if ("technik" in a or "entwicklung" in a) else ("Kaufmännisch/Finanzen" if ("finanz" in a or "kaufm" in a) else "Geschäftsführung")
    def kontakt_fuer(b):
        for x in kontakte:
            if x.get("zustaendig") == b:
                return x
        return next((x for x in kontakte if x.get("zustaendig") in ("alle Fragen", "Geschäftsführung")), kontakte[0] if kontakte else None)
    gruppen = {}
    for q in sorted(offene, key=lambda q: (q.get("prioritaet", 3), q.get("antwort_bis") or "")):
        x = kontakt_fuer(bereich(q))
        schl = (x or {}).get("mail") or (x or {}).get("name") or bereich(q)
        gruppen.setdefault(schl, {"kontakt": x, "bereich": bereich(q), "fragen": []})["fragen"].append(q)
    out = []
    for schl, g in gruppen.items():
        x = g["kontakt"] or {}
        name = x.get("name") or g["bereich"]

        bis = min([q.get("antwort_bis") for q in g["fragen"] if q.get("antwort_bis")] or [None])
        bis_txt = ""
        if bis:
            bis_txt = " bis zum " + dt.date.fromisoformat(bis).strftime("%d.%m.%Y")
        zeilen = []
        for i, q in enumerate(g["fragen"], 1):
            zeilen.append(f"{i}. {q['frage']}" + (" (besonders wichtig)" if q.get("prioritaet") == 1 else ""))
        NL = "\n"
        anrede = f"Guten Tag {x['name'].strip()}," if x.get("name") else "Guten Tag,"
        text = (anrede + NL + NL
                + f"für den ZIM-Antrag{(' der ' + firma) if firma else ''} fehlen uns noch einige Angaben, die nur Sie liefern können. "
                + f"Wir wären dankbar für eine kurze Rückmeldung{bis_txt} – Stichpunkte genügen, Unterlagen gern als Anhang." + NL + NL
                + NL.join(zeilen) + NL + NL
                + "Wenn sich etwas leichter im Gespräch klären lässt, sagen Sie gern Bescheid – dann nehmen wir es ins nächste Treffen." + NL + NL
                + "Vielen Dank und viele Grüße")
        out.append({"schluessel": re.sub(r"[^A-Za-z0-9]+", "_", schl)[:40], "an_name": name, "an_mail": x.get("mail") or "",
                    "betreff": f"ZIM-Antrag: {len(g['fragen'])} offene Fragen" + (f" (Antwort bis {dt.date.fromisoformat(bis).strftime('%d.%m.')})" if bis else ""),
                    "text": text, "fragen": g["fragen"]})
    return out


def mailto(an, betreff, text):
    from urllib.parse import quote
    return f"mailto:{an}?subject={quote(betreff)}&body={quote(text)}"


def verlauf(k):
    """Je Treffen: was eingegeben wurde, was der Berater entschieden hat, was daraus wurde (Prüfpfad)."""
    a = akte(k) or {}
    fragen = a.get("fragen", [])
    kand = {x["id"]: x for x in a.get("kandidaten", [])}
    out = []
    for nr in laeufe(k):
        o = ordner(k) / "laeufe" / str(nr)
        ein, e = _lies(o / "eingabe.json", {}), _lies(o / "ergebnis.json", {})
        ent = _lies(o / "entscheidungen_uebernommen.json", {})
        pm = e.get("projektmanagement", {})
        out.append({
            "nr": nr, "datum": pm.get("datum") or "", "ordner": o,
            "notizen": ((ein.get("notizen") or "") + (chr(10) * 2 if ein.get("notizen") and ein.get("eingaenge") else "")
                        + (chr(10) * 2).join(f"{KANAELE.get(x.get('art'), '•')} {x.get('art')} vom {x.get('datum')}" + (f" ({x['von']})" if x.get("von") else "") + ":" + chr(10) + x.get("text", "")
                                             for x in ein.get("eingaenge", []))),
            "antworten": ein.get("antworten_runde2", ""),
            "unterlagen": "\n\n".join(u.get("text", "") for u in ein.get("unterlagen", [])), "eigene_quellen": ein.get("gate_b_freigabe", ""),
            "vorschlaege": [v for v in ent.get("vorschlaege", {}).values() if v.get("status") not in (None, "offen")],
            "quellen": [kand.get(q, {"id": q}) for q, ja in ent.get("quellen", {}).items() if ja],
            "beantwortet": [q for q in fragen if q.get("beantwortet_runde") == nr],
            "neu_gefragt": [q for q in fragen if q.get("erstellt_runde") == nr],
            "woerter": sum(len(re.sub(r"\[OFFEN[^\]]*\]", " ", x.get("antragstext", "")).split()) for x in e.get("abschnitte", [])),
            "offen": (e.get("checks") or {}).get("offen"),
        })
    return out


def lauf_ordner(k, nr=None):
    l = laeufe(k)
    return ordner(k) / "laeufe" / str(nr or (l[-1] if l else 1))


def tage_bis(frist):
    try:
        return (dt.date.fromisoformat(str(frist)[:10]) - dt.date.today()).days
    except Exception:
        return None


def ampel(k):
    p, e = projekt(k), ergebnis(k)
    tage = tage_bis(p.get("abgabefrist"))
    offen = len((e or {}).get("projektmanagement", {}).get("offene_fragen", [])) if e else None
    prio1 = sum(1 for q in (e or {}).get("projektmanagement", {}).get("offene_fragen", []) if q.get("prioritaet") == 1) if e else 0
    if tage is None:
        return "⚪", "keine Frist", tage, offen
    if tage < 0:
        return "🔴", "Frist überschritten", tage, offen
    if prio1 and tage <= 21:
        return "🔴", f"{tage} Tage, {prio1} wichtige Punkte offen", tage, offen
    if offen and tage <= 42:
        return "🟡", f"{tage} Tage, {offen} offene Punkte", tage, offen
    return "🟢", f"{tage} Tage", tage, offen


# ---------------- Entscheidungen des Beraters ----------------
def entscheidungen(k):
    return _lies(ordner(k) / "entscheidungen.json", {"vorschlaege": {}, "quellen": {}, "hinweise": {}, "fragen": {}})


def speichere_entscheidungen(k, d):
    _schreib(ordner(k) / "entscheidungen.json", d)


def uebernahme_text(k):
    """Was aus den Entscheidungen in das nächste Treffen übernommen wird (als Angaben des Kunden bzw. Freigaben)."""
    d = entscheidungen(k)
    zeilen = []
    for v in d.get("vorschlaege", {}).values():
        was = ("„" + v["teil"] + "“ (in: " + v["satz"] + ")") if v.get("teil") else v["satz"]
        if v.get("status") == "bestätigt":
            zeilen.append("Vom Kunden bestätigt: " + was)
        elif v.get("status") == "geändert" and v.get("text", "").strip():
            zeilen.append("Vom Kunden korrigiert (statt des Vorschlags " + was + "): " + v["text"].strip())
        elif v.get("status") == "abgelehnt":
            zeilen.append("Vom Kunden verworfen, bitte nicht erneut vorschlagen: " + was)
    quellen = sorted([q for q, ja in d.get("quellen", {}).items() if ja], key=lambda x: int(re.sub(r"\D", "", x) or 0))
    return "\n".join(zeilen), ", ".join(quellen)


# ---------------- Projekt-Steckbrief (vom Berater bestätigt/ergänzt) ----------------
def steckbrief(k):
    return _lies(ordner(k) / "steckbrief.json")


def speichere_steckbrief(k, punkte, bestaetigt):
    _schreib(ordner(k) / "steckbrief.json", {"punkte": punkte, "bestaetigt": bestaetigt, "datum": dt.date.today().isoformat() if bestaetigt else None})


# ---------------- Planung ----------------
def planung(k):
    return _lies(ordner(k) / "planung.json")


def speichere_planung(k, pl):
    _schreib(ordner(k) / "planung.json", pl)


def rechne_planung(pl, kontext=None):
    r = subprocess.run(["node", str(N8N / "planung" / "rechne_cli.js")], input=json.dumps({"planung": pl, "kontext": kontext or {}}, ensure_ascii=False),
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(r.stderr[-500:])
    return json.loads(r.stdout)


def berater_texte(k):
    """Vom Berater bearbeitete Abschnitte des aktuellen Antrags: {abschnitt_id: {text, am, art}}."""
    return _lies(ordner(k) / "berater_texte.json", {})


def speichere_berater_texte(k, d):
    _schreib(ordner(k) / "berater_texte.json", {a: v for a, v in d.items() if v and str(v.get("text", "")).strip()})


def planung_aendert_arbeitsplan(alt, neu):
    """True, wenn sich etwas geändert hat, das im Text von Teil C steht (Arbeitspakete, Personal, Laufzeit, Start)."""
    sicht = lambda p: json.dumps({"ap": (p or {}).get("arbeitspakete"), "pers": (p or {}).get("personal"),
                                  "pr": {x: ((p or {}).get("projekt") or {}).get(x) for x in ("projektstart", "laufzeit_monate")}}, sort_keys=True, ensure_ascii=False)
    return sicht(alt) != sicht(neu)


def teil_c_an_planung(k, alt_planung=None):
    """Planung wurde geändert → Fließtext von Teil C per KI anpassen (nur die geänderten Stellen) und als aktuelle Fassung speichern.
    → Liste der Änderungen (aus dem Planungsvergleich des Codes)."""
    import ki_anpassung
    l = laeufe(k)
    if not l:
        return []
    o = ordner(k) / "laeufe" / str(l[-1])
    roh, e = _lies(o / "roh_ki_antworten.json"), _lies(o / "ergebnis.json", {})
    if not roh or "form" not in roh:
        return []
    bt = berater_texte(k)
    bisher = (bt.get("C") or {}).get("text") or next((a.get("antragstext", "") for a in e.get("abschnitte", []) if a["id"] == "C"), "")
    form = dict(roh["form"], planung=planung(k))
    liste, betroffen = ki_anpassung.planung_aenderungen(alt_planung, planung(k)) if alt_planung else ([], {"*"})
    if alt_planung and not liste:
        return []
    text, _ = ki_anpassung.teil_c_anpassen(re.sub(r"[ \t]*\[\d+\]", "", bisher), form, liste, betroffen)
    bt["C"] = {"text": text, "am": dt.datetime.now().isoformat(timespec="minutes"), "art": "KI: an die Projektplanung angepasst", "aenderungen": liste}
    speichere_berater_texte(k, bt)
    return liste


def antrag_aktualisieren(k):
    """Planung geändert → Antrag des letzten Laufs ohne KI neu berechnen (Arbeitsplan, Zeitplan, Kosten in Teil C, Prüfungen).
    Der KI-Fließtext bleibt; er wird beim nächsten Lauf an die neue Planung angepasst. Gibt die Laufnummer zurück (oder None)."""
    l, pl = laeufe(k), planung(k)
    if not l:
        return None
    o = ordner(k) / "laeufe" / str(l[-1])
    roh = _lies(o / "roh_ki_antworten.json")
    if not roh or "form" not in roh:
        return None
    if pl:
        roh["form"]["planung"] = pl
    roh["form"]["berater_texte"] = berater_texte(k) or None
    form = dict(roh["form"], abbildungen=json.dumps(abbildungen_fuer_lauf(k, mit_bild=True), ensure_ascii=False))  # Bilder nur für die Berechnung, nicht in roh speichern
    r = subprocess.run(["node", str(N8N / "n8n_sim.js")], input=json.dumps({"cmd": "code", "form": form, "antworten": roh["antworten"]}, ensure_ascii=False),
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(r.stderr[-500:])
    import base64
    item = json.loads(r.stdout)
    res, alt = item["json"], _lies(o / "ergebnis.json", {})
    for key in ("laufzeit_s", "usage"):
        if key in alt:
            res[key] = alt[key]
    res["planung_aktualisiert"] = dt.datetime.now().isoformat(timespec="minutes")
    _schreib(o / "roh_ki_antworten.json", roh)
    _schreib(o / "ergebnis.json", res)
    (o / "ergebnis.html").write_text('<!doctype html><meta charset="utf-8"><body style="background:#fafafa;padding:16px">' + res.get("html", "") + "</body>", encoding="utf-8")
    for key, datei in (("antrag", "Antragsentwurf_Demo.docx"), ("beraterbericht", "Beraterbericht.docx")):
        if key in item.get("binary", {}):
            (o / datei).write_bytes(base64.b64decode(item["binary"][key]["data"]))
    if isinstance(res.get("projektakte"), dict) and res["projektakte"].get("akte_version"):
        _schreib(o / "projektakte.json", res["projektakte"]); _schreib(ordner(k) / "akte.json", res["projektakte"])
        _korrektur_in_akte(k)
    return l[-1]


# ---------------- Fragen: Korrektur durch den Berater ----------------
def fragen_aktuell(k, e=None):
    """Alle Fragen des letzten Laufs, mit den Korrekturen des Beraters für diesen Lauf (Abgleich der KI überstimmt)."""
    e = e or ergebnis(k) or {}
    fragen = [dict(q) for q in (e.get("projektmanagement") or {}).get("fragen_alle") or (e.get("projektakte") or {}).get("fragen") or []]
    korr = (projekt(k) or {}).get("fragen_korrektur") or {}
    lauf = (laeufe(k) or [0])[-1]
    for q in fragen:
        c = korr.get(q["id"])
        if c and c.get("lauf") == lauf:
            q["status"] = c["status"]; q["korrigiert"] = c.get("am", "")
            if c["status"] == "beantwortet" and not q.get("antwort"):
                q["antwort"] = "vom Berater als erledigt markiert"
    return fragen


def frage_status_setzen(k, qid, status):
    """Berater korrigiert den Status einer Frage ('beantwortet' oder 'beim Kunden'). Gilt für den aktuellen Lauf und geht in die Akte für den nächsten Lauf."""
    p = projekt(k)
    korr = p.setdefault("fragen_korrektur", {})
    korr[qid] = {"status": status, "lauf": (laeufe(k) or [0])[-1], "am": dt.datetime.now().isoformat(timespec="minutes")}
    speichere_projekt(k, p)
    a = akte(k)
    if a:
        for q in a.get("fragen", []):
            if q["id"] == qid:
                q["status"] = status
                if status == "beantwortet" and not q.get("antwort"):
                    q["antwort"] = "vom Berater als erledigt markiert"
        _schreib(ordner(k) / "akte.json", a)


def _korrektur_in_akte(k):
    """Nach einer Neuberechnung: Korrekturen des Beraters wieder in die Akte übernehmen."""
    a, korr, lauf = akte(k), (projekt(k) or {}).get("fragen_korrektur") or {}, (laeufe(k) or [0])[-1]
    if not a or not korr:
        return
    for q in a.get("fragen", []):
        c = korr.get(q["id"])
        if c and c.get("lauf") == lauf:
            q["status"] = c["status"]
    _schreib(ordner(k) / "akte.json", a)


# ---------------- Abbildungen (Kunde: Teil A, Internet: Teil B) ----------------
BILD_MAX_BREITE = 1800  # Pixel – größere Bilder werden verkleinert (Word-Datei bleibt handlich)


def abbildungen(k):
    return _lies(ordner(k) / "abbildungen.json", [])


def _abb_speichern(k, liste):
    _schreib(ordner(k) / "abbildungen.json", liste)


def abbildung_hinzufuegen(k, daten, dateiname, abschnitt, titel, quelle, herkunft, **extra):
    """Bild speichern (PNG/JPEG; andere Formate → PNG), Größe merken. herkunft: 'Kunde' oder 'Internet'."""
    from PIL import Image
    bild = Image.open(io.BytesIO(daten))
    bild.load()
    if bild.width > BILD_MAX_BREITE:
        bild = bild.resize((BILD_MAX_BREITE, round(bild.height * BILD_MAX_BREITE / bild.width)))
    fmt = "JPEG" if (bild.format or "").upper() in ("JPEG", "JPG") and bild.mode == "RGB" else "PNG"
    if fmt == "PNG" and bild.mode not in ("RGB", "RGBA", "L", "P"):
        bild = bild.convert("RGBA")
    liste = abbildungen(k)
    nr = max([x["id"] for x in liste] + [0]) + 1
    ziel = ordner(k) / "abbildungen" / f"abbildung_{nr}.{'jpg' if fmt == 'JPEG' else 'png'}"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    bild.save(ziel, fmt)
    quelle = (quelle or "").strip() or ("Unterlagen des Kunden" if herkunft == "Kunde" else dateiname)  # Quellenangabe ist Pflicht
    eintrag = {"id": nr, "abschnitt": abschnitt, "titel": titel.strip(), "quelle": quelle, "herkunft": herkunft, "datei": ziel.name,
               "mime": "image/jpeg" if fmt == "JPEG" else "image/png", "breite_px": bild.width, "hoehe_px": bild.height,
               "original": dateiname, "am": dt.datetime.now().isoformat(timespec="minutes"), **extra}
    liste.append(eintrag)
    _abb_speichern(k, liste)
    return eintrag


def kandidat_bild(kandidat):
    """Bilddaten einer gefundenen Marktgrafik: Bilddatei von der Seite oder – bei Berichten – die Grafik der PDF-Seite (ausgeschnitten)."""
    import urllib.request
    if kandidat.get("pdf_seite"):
        if str(N8N) not in sys.path:
            sys.path.insert(0, str(N8N))
        import pdf_seite
        return pdf_seite.aus_url(kandidat["bild_url"], int(kandidat["pdf_seite"]))
    req = urllib.request.Request(kandidat["bild_url"], headers={"User-Agent": "Mozilla/5.0 (compatible; Glasbox-Recherchepruefung)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def abbildung_aus_internet(k, kandidat, abschnitt, titel):
    """Marktgrafik eines geprüften Recherche-Kandidaten herunterladen und übernehmen (Nutzungsrecht hat der Berater bestätigt)."""
    daten = kandidat_bild(kandidat)
    quelle = (kandidat.get("quelle") or "") + (f" ({kandidat['jahr']})" if kandidat.get("jahr") else "") + f", {kandidat.get('link', '')}"
    return abbildung_hinzufuegen(k, daten, kandidat["bild_url"].split("/")[-1] + (f" (Seite {kandidat['pdf_seite']})" if kandidat.get("pdf_seite") else ""), abschnitt, titel, quelle, "Internet",
                                 kandidat_id=kandidat.get("id"), bild_url=kandidat["bild_url"], lizenz=kandidat.get("lizenz", ""), rechte_geklaert=True)


def abbildung_aendern(k, nr, **felder):
    liste = abbildungen(k)
    for x in liste:
        if x["id"] == nr:
            x.update(felder)
    _abb_speichern(k, liste)


def abbildung_loeschen(k, nr):
    liste = abbildungen(k)
    for x in [x for x in liste if x["id"] == nr]:
        (ordner(k) / "abbildungen" / x["datei"]).unlink(missing_ok=True)
    _abb_speichern(k, [x for x in liste if x["id"] != nr])


def abbildungen_fuer_lauf(k, mit_bild=False):
    """Für Lauf und Neuberechnung: Abbildungen in Antragsreihenfolge (A1 … B4), mit Pfad bzw. Base64."""
    import base64
    reihenfolge = ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "B1", "B2", "B3", "B4", "C"]
    out = []
    for x in sorted([x for x in abbildungen(k) if x.get("abschnitt") in reihenfolge], key=lambda x: (reihenfolge.index(x["abschnitt"]), x["id"])):  # nur zugeordnete
        pfad = ordner(k) / "abbildungen" / x["datei"]
        if not pfad.exists():
            continue
        e = {f: x.get(f) for f in ("id", "abschnitt", "titel", "quelle", "mime", "breite_px", "hoehe_px", "datei", "herkunft")}
        e.update({"b64": base64.b64encode(pfad.read_bytes()).decode()} if mit_bild else {"pfad": str(pfad)})
        out.append(e)
    g = personal_grafik(k)  # Teil C, Unterabschnitt Personalplanung: automatisch aus der Projektplanung
    if g:
        pfad = ordner(k) / "abbildungen" / g["datei"]
        g.update({"b64": base64.b64encode(pfad.read_bytes()).decode()} if mit_bild else {"pfad": str(pfad)})
        out.append(g)
    return out


def personal_zeilen(pl):
    """Personen mit Einsatz: [(person, {AP-ID: PM}, Summe)] in Reihenfolge der Personalliste."""
    aps = pl.get("arbeitspakete") or []
    out = []
    for pe in pl.get("personal") or []:
        je = {a["id"]: sum((z.get("pm") or 0) for z in a.get("personal", []) if z.get("person") == pe.get("id")) for a in aps}
        if any(je.values()):
            out.append((pe, je, sum(je.values())))
    return out


def person_name(pe):
    """„Tobias Brandt“ + Rolle, sonst nur die Rolle."""
    rolle = (pe.get("rolle") or pe.get("id") or "").strip()
    return (pe.get("name") or "").strip(), rolle


def personal_grafik(k):
    """Personaleinsatz als Matrix Person × Arbeitspaket: Zelle = Personenmonate, je dunkler desto mehr; Summen am Rand.
    → Abbildungs-Eintrag (abschnitt C, id „personal“) oder None, wenn noch keine Personenmonate geplant sind."""
    pl, p = planung(k), projekt(k) or {}
    if not pl:
        return None
    zeilen, aps = personal_zeilen(pl), pl.get("arbeitspakete") or []
    if not zeilen or not aps:
        return None
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    TEXT, GRAU, HELL = "#1f2933", "#64748b", "#f1f5f9"
    cmap = LinearSegmentedColormap.from_list("teal", ["#d5efe9", "#0f766e"])
    maxv = max(v for _, je, _ in zeilen for v in je.values()) or 1
    n_r, n_c = len(zeilen), len(aps)
    fig, ax = plt.subplots(figsize=(1.15 * (n_c + 1) + 2.6, 0.62 * (n_r + 1) + 1.0), dpi=200)
    zelle = lambda x, y, farbe: ax.add_patch(plt.Rectangle((x + 0.04, y + 0.06), 0.92, 0.88, color=farbe, linewidth=0))
    for i, (pe, je, summe) in enumerate(zeilen):
        y = n_r - i
        for j, a in enumerate(aps):
            v = je.get(a["id"]) or 0
            if v:
                anteil = 0.25 + 0.75 * v / maxv
                zelle(j, y, cmap(anteil))
                ax.text(j + 0.5, y + 0.5, f"{v:g}".replace(".", ","), ha="center", va="center", fontsize=9, fontweight="bold",
                        color="white" if anteil > 0.6 else TEXT)
            else:
                zelle(j, y, HELL)
                ax.text(j + 0.5, y + 0.5, "–", ha="center", va="center", fontsize=9, color="#94a3b8")
        zelle(n_c + 0.15, y, "#e2e8f0")
        ax.text(n_c + 0.65, y + 0.5, f"{summe:g}".replace(".", ","), ha="center", va="center", fontsize=9, fontweight="bold", color=TEXT)
        name, rolle = person_name(pe)
        ax.text(-0.15, y + 0.62 if name else y + 0.5, name or rolle, ha="right", va="center", fontsize=8.5, color=TEXT, fontweight="bold" if name else "normal")
        if name:
            ax.text(-0.15, y + 0.3, rolle[:42], ha="right", va="center", fontsize=7.5, color=GRAU)
    for j, a in enumerate(aps):  # Spaltensummen
        s_ = sum(je.get(a["id"]) or 0 for _, je, _ in zeilen)
        zelle(j, 0, "#e2e8f0")
        ax.text(j + 0.5, 0.5, f"{s_:g}".replace(".", ","), ha="center", va="center", fontsize=9, fontweight="bold", color=TEXT)
        ax.text(j + 0.5, n_r + 1.32, a["id"], ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=TEXT)
        ax.text(j + 0.5, n_r + 1.02, (a.get("titel") or "")[:16], ha="center", va="bottom", fontsize=6.5, color=GRAU)
    gesamt = sum(z[2] for z in zeilen)
    zelle(n_c + 0.15, 0, "#cbd5e1")
    ax.text(n_c + 0.65, 0.5, f"{gesamt:g}".replace(".", ","), ha="center", va="center", fontsize=9.5, fontweight="bold", color=TEXT)
    ax.text(n_c + 0.65, n_r + 1.32, "Summe", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=TEXT)
    ax.text(-0.15, 0.5, "Summe je AP", ha="right", va="center", fontsize=8.5, fontweight="bold", color=TEXT)
    ax.set_xlim(-0.1, n_c + 1.2)
    ax.set_ylim(-0.1, n_r + 1.75)
    ax.axis("off")
    ax.set_title("Personaleinsatz in Personenmonaten (PM) – je dunkler, desto höher der Einsatz", fontsize=8.5, color=GRAU, loc="left", pad=4)
    fig.tight_layout()
    ziel = ordner(k) / "abbildungen" / "personaleinsatz_teil_c.png"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ziel, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    from PIL import Image
    w, h = Image.open(ziel).size
    return {"id": "personal", "abschnitt": "C", "titel": "Personaleinsatz je Person und Arbeitspaket (Personenmonate)",
            "quelle": "Projektplanung " + (p.get("stammdaten", {}).get("firma") or ""), "mime": "image/png", "breite_px": w, "hoehe_px": h,
            "datei": ziel.name, "herkunft": "Planung"}


def arbeitsplan_grafik(k):
    """Grafik für Teil C aus der Projektplanung: Zeitplan der Arbeitspakete mit Meilensteinen, Personenmonaten und Kosten je AP.
    Nur wenn Arbeitspakete mit Zeitraum vorliegen. → Abbildungs-Eintrag (abschnitt C) oder None."""
    pl, p = planung(k), projekt(k) or {}
    if not pl or not any(a.get("start_monat") and a.get("ende_monat") for a in pl.get("arbeitspakete", [])):
        return None
    try:
        r = rechne_planung(pl, p.get("stammdaten", {}))
    except Exception:  # noqa: BLE001
        return None
    balken = [b for b in (r.get("gantt") or {}).get("balken", []) if b.get("start") and b.get("ende")]
    if not balken:
        return None
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    kosten = {x["ap"]: x for x in r.get("ap_kosten") or []}
    monate = (r.get("gantt") or {}).get("monate") or []
    L = max([r["gantt"].get("laufzeit") or 0] + [b["ende"] for b in balken])
    TEAL, TEXT, GRAU = "#0f766e", "#1f2933", "#64748b"
    fig, ax = plt.subplots(figsize=(8.6, 0.55 * len(balken) + 1.4), dpi=200)
    for i, b in enumerate(balken):
        y = len(balken) - 1 - i
        ax.barh(y, b["ende"] - b["start"] + 1, left=b["start"] - 0.5, height=0.4, color=TEAL)
        for m in b.get("meilensteine") or []:
            if m.get("monat"):
                ax.plot(m["monat"] + 0.5, y, marker="D", markersize=6, color=TEXT, markeredgecolor="white", markeredgewidth=1.2, zorder=3)
        kz = kosten.get(b["id"]) or {}
        pm = b.get("pm") if b.get("pm") is not None else kz.get("pm")
        summe = kz.get("summe_geplant") or 0
        info = (f"{pm:g} PM" if pm is not None else "PM offen") + " · " + (f"{summe:,.0f} €".replace(",", ".") if summe else "Kosten offen")
        ax.text(L + 0.9, y, info, va="center", ha="left", fontsize=8, color=TEXT)
    ax.set_yticks(range(len(balken)))
    ax.set_yticklabels([f"{b['id']} {b.get('titel', '')}"[:38] for b in reversed(balken)], fontsize=8, color=TEXT)
    schritt = 3 if L > 12 else 1
    ticks = list(range(1, L + 1, schritt))
    ax.set_xticks(ticks)
    ax.set_xticklabels([monate[t - 1]["label"] if t - 1 < len(monate) else f"M{t}" for t in ticks], fontsize=7, color=GRAU)
    ax.set_xlim(0.5, L + 1)
    ax.grid(axis="x", color="#e2e8f0", linewidth=0.8)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(length=0)
    gesamt_pm = sum((kosten.get(b["id"]) or {}).get("pm") or 0 for b in balken)
    gesamt_eur = sum((kosten.get(b["id"]) or {}).get("summe_geplant") or 0 for b in balken)
    ax.set_title(f"Laufzeit {L} Monate · {gesamt_pm:g} Personenmonate · geplante Kosten {gesamt_eur:,.0f} €".replace(",", ".") + "   ◆ Meilenstein",
                 fontsize=8.5, color=GRAU, loc="left", pad=8)
    fig.tight_layout()
    ziel = ordner(k) / "abbildungen" / "arbeitsplan_teil_c.png"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ziel, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    from PIL import Image
    w, h = Image.open(ziel).size
    return {"id": "plan", "abschnitt": "C", "titel": "Arbeitsplan – Zeitraum, Meilensteine, Personenmonate und geplante Kosten je Arbeitspaket",
            "quelle": "Projektplanung " + (p.get("stammdaten", {}).get("firma") or ""), "mime": "image/png", "breite_px": w, "hoehe_px": h,
            "datei": ziel.name, "herkunft": "Planung"}


def arbeitsplan_aus_antrag(k):
    """Leere Projektplanung mit dem strukturierten Arbeitsplan aus dem Antragsentwurf (Fachexperte) befüllen.
    Personen, Zeiträume und PM sind Vorschläge (Status „offen“) – Namen, Gehälter und PM klärt der Berater mit dem Kunden."""
    e, pl = ergebnis(k) or {}, dict(planung(k) or {})
    vor = e.get("arbeitsplan_vorschlag") or []
    if not vor:
        return 0
    personen, aps = [], []
    for a in vor:
        einsatz = []
        for z in a.get("personal") or []:
            schl = (z.get("name") or z.get("rolle") or "").strip().lower()
            if not schl:
                continue
            p_ = next((x for x in personen if x["_schl"] == schl), None)
            if not p_:
                p_ = {"id": f"P{len(personen) + 1}", "rolle": z.get("rolle") or "", "name": z.get("name") or "", "qualifikation": z.get("qualifikation") or "",
                      "status": "offen", "_schl": schl}
                personen.append(p_)
            einsatz.append({"person": p_["id"], "pm": z.get("pm")})
        aps.append({"id": a.get("id"), "titel": a.get("titel", ""), "start_monat": a.get("start_monat"), "ende_monat": a.get("ende_monat"), "ziel": a.get("ziel", ""),
                    "taetigkeiten": a.get("taetigkeiten") or [], "meilensteine": [m for m in a.get("meilensteine") or [] if m.get("monat")],
                    "freigabe": "offen", "personal": einsatz, "kosten": []})
    pl["personal"] = [{k_: v for k_, v in x.items() if k_ != "_schl" and v != ""} for x in personen]
    pl["arbeitspakete"] = aps
    pl.setdefault("hinweis", "Arbeitsplan aus dem Antragsentwurf übernommen – mit dem Kunden abstimmen")
    speichere_planung(k, pl)
    return len(aps)


def pm_abweichungen(k):
    """Personenmonate, die der Kunde je Person und Arbeitspaket genannt hat, gegen die Projektplanung: Liste der Abweichungen.
    Jede Zeile: {ap, person, kunde (PM laut Kunde), planung (PM in der Planung oder None), dok}."""
    e, pl = ergebnis(k) or {}, planung(k) or {}
    if not pl.get("arbeitspakete"):
        return []
    nach = lambda n: (n or "").strip().lower().split(" ")[-1] if (n or "").strip() else ""
    pid = {nach(p.get("name") or p.get("rolle")): p["id"] for p in pl.get("personal") or []}
    aus = []
    for z in e.get("arbeitsplan_kunde") or []:
        ap = next((a for a in pl["arbeitspakete"] if str(a.get("id", "")).upper().replace(" ", "") == z["ap"]), None)
        if not ap:
            continue
        ist = next((x.get("pm") for x in ap.get("personal") or [] if x.get("person") == pid.get(nach(z["person"]))), None)
        if ist is None or abs(float(ist or 0) - float(z["pm"])) > 0.01:
            aus.append({"ap": z["ap"], "person": z["person"], "kunde": z["pm"], "planung": ist, "dok": z.get("dok", "")})
    return aus


def pm_aus_kundenangaben(k):
    """Die vom Kunden genannten Personenmonate in die Projektplanung übernehmen (fehlende Einträge ergänzen, abweichende korrigieren)."""
    pl = dict(planung(k) or {})
    offen = pm_abweichungen(k)
    if not offen:
        return 0
    nach = lambda n: (n or "").strip().lower().split(" ")[-1] if (n or "").strip() else ""
    personal = list(pl.get("personal") or [])
    for z in offen:
        p_ = next((p for p in personal if nach(p.get("name") or p.get("rolle")) == nach(z["person"])), None)
        if not p_:
            p_ = {"id": f"P{len(personal) + 1}", "rolle": z["person"], "name": z["person"], "status": "offen"}
            personal.append(p_)
        ap = next(a for a in pl["arbeitspakete"] if str(a.get("id", "")).upper().replace(" ", "") == z["ap"])
        ap["personal"] = [x for x in ap.get("personal") or [] if x.get("person") != p_["id"]] + [{"person": p_["id"], "pm": z["kunde"]}]
    pl["personal"] = personal
    speichere_planung(k, pl)
    return len(offen)


# ---------------- Unterlagen (Text aus Dateien) ----------------
def text_aus_datei(name, daten):
    n = name.lower()
    if n.endswith((".txt", ".md", ".csv")):
        return daten.decode("utf-8", errors="replace")
    if n.endswith(".docx"):
        xml = zipfile.ZipFile(io.BytesIO(daten)).read("word/document.xml").decode("utf-8")
        return re.sub(r"<[^>]+>", "", re.sub(r"</w:p>", "\n", xml))
    if n.endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join((s.extract_text() or "") for s in PdfReader(io.BytesIO(daten)).pages)
    raise ValueError("Dateityp nicht unterstützt (txt, md, docx, pdf)")


# ---------------- Lauf starten und überwachen ----------------
def lauf_aktiv(k):
    return _lies(ordner(k) / "lauf_aktiv.json")


# ---------------- Neuer Input vom Kunden (Treffen, Telefonat, E-Mail) ----------------
KANAELE = {"Treffen": "🤝", "Telefonat": "📞", "E-Mail": "✉️"}


def eingang(k):
    return _lies(ordner(k) / "eingang.json", [])


def input_hinzufuegen(k, art, datum, text, antworten=None, von="", unterlagen=""):
    """Input sammeln – noch kein Lauf. antworten: {Frage-ID: Antworttext}."""
    l = eingang(k)
    l.append({"id": max([x["id"] for x in l] + [0]) + 1, "art": art, "datum": datum, "von": von, "text": text.strip(),
              "antworten": {q: t.strip() for q, t in (antworten or {}).items() if t and t.strip()}, "unterlagen": unterlagen.strip(),
              "erfasst_am": dt.datetime.now().isoformat(timespec="minutes"), "eingearbeitet_in": None})
    _schreib(ordner(k) / "eingang.json", l)


def input_loeschen(k, nid):
    _schreib(ordner(k) / "eingang.json", [x for x in eingang(k) if x["id"] != nid])


def input_offen(k):
    return [x for x in eingang(k) if not x.get("eingearbeitet_in")]


def antworten_eingegangen(k):
    """Antworten aus gesammelten, noch nicht eingearbeiteten Inputs: {Frage-ID: 'E-Mail vom …'}."""
    out = {}
    for x in input_offen(k):
        for q in x.get("antworten", {}):
            out[q] = f"{x['art']} vom {x['datum']}"
    return out


def mail_gesendet(k, an_name, fragen_ids, datum=None):
    """Mail an den Kunden als gesendet vermerken → Fragen gelten als „per E-Mail angefragt“."""
    p = projekt(k)
    datum = datum or dt.date.today().isoformat()
    p.setdefault("mails", []).append({"an": an_name, "datum": datum, "fragen": list(fragen_ids)})
    for q in fragen_ids:
        p.setdefault("fragen_angefragt", {})[q] = {"per": "E-Mail", "am": datum, "an": an_name}
    speichere_projekt(k, p)


def eingaenge_fuer_lauf(k):
    """Gesammelte Inputs → Liste für den Lauf (je Kontakt ein Dokument mit Kanal, Datum und den Antworten je Frage-ID)."""
    fragen = {q["id"]: q["frage"] for q in (akte(k) or {}).get("fragen", [])}
    out = []
    for x in input_offen(k):
        text = x.get("text", "")
        if x.get("antworten"):
            NL = chr(10)
            text += (NL + NL if text else "") + "Antworten auf offene Fragen:" + NL + NL.join(f"{q} ({fragen.get(q, '')}): {t}" for q, t in x["antworten"].items())
        out.append({"id": x["id"], "art": x["art"], "datum": x["datum"], "von": x.get("von", ""), "text": text})
    return out


def starte_lauf_aus_eingang(k, quellen_text=""):
    """Alle gesammelten Inputs in einem Lauf einarbeiten."""
    offen = input_offen(k)
    eing = eingaenge_fuer_lauf(k)
    unterl = (chr(10) * 2).join(x["unterlagen"] for x in offen if x.get("unterlagen"))
    datum = max([x["datum"] for x in offen] + [dt.date.today().isoformat()]) if offen else dt.date.today().isoformat()
    return starte_lauf(k, datum, "", "", unterl, quellen_text, eingaenge=eing)


def starte_lauf(k, datum, notizen, antworten, unterlagen, quellen_text, eingaenge=None):
    p, alt = projekt(k), akte(k)
    nr = (laeufe(k)[-1] if laeufe(k) else 0) + 1
    ziel = ordner(k) / "laeufe" / str(nr)
    ziel.mkdir(parents=True, exist_ok=True)
    uebernahme, freigaben = uebernahme_text(k)
    antworten_ges = "\n".join(x for x in [antworten.strip(), uebernahme.strip()] if x)
    fall = {"stammdaten": p.get("stammdaten", {}), "notizen": notizen, "antworten_runde2": antworten_ges, "gate_b_freigabe": quellen_text,
            "unterlagen": [{"titel": "Unterlagen des Kunden", "text": unterlagen}] if unterlagen.strip() else [], "vorhandene_unterlagen": p.get("vorhandene_unterlagen", [])}
    if steckbrief(k):
        fall["steckbrief"] = steckbrief(k)
    if berater_texte(k):
        fall["berater_fassung"] = berater_texte(k)
    if eingaenge:
        fall["eingaenge"] = eingaenge
    if abbildungen_fuer_lauf(k):
        fall["abbildungen"] = abbildungen_fuer_lauf(k)
    import pm  # hier, nicht oben: pm baut auf diesem Modul auf
    if pm.hausregeln_text():
        fall["hausregeln"] = pm.hausregeln_text()
    urteil = p.get("berater_urteil") or {}
    if (urteil.get("notiz") or "").strip() and str(urteil.get("fassung", "")).split("|")[0] == str(nr - 1):
        fall["berater_hinweis"] = urteil["notiz"].strip()  # „Was fehlt noch?“ zur letzten Fassung → Arbeitsauftrag an den Lektor
    _schreib(ziel / "eingabe.json", fall)
    befehl = [sys.executable, "-u", str(N8N / "run_copilot.py"), "--fall", str(ziel / "eingabe.json"), "--out", str(ziel), "--datum", datum]
    if alt:
        _schreib(ziel / "akte_vorher.json", alt)
        befehl += ["--akte", str(ziel / "akte_vorher.json")]
    if planung(k):
        _schreib(ziel / "planung.json", {"planung": planung(k)})
        befehl += ["--planung", str(ziel / "planung.json")]
    if p.get("abgabefrist"):
        befehl += ["--frist", str(p["abgabefrist"])]
    if freigaben:
        befehl += ["--freigeben", freigaben]
    log = open(ziel / "protokoll.txt", "w", encoding="utf-8")
    proc = subprocess.Popen(befehl, stdout=log, stderr=subprocess.STDOUT, cwd=str(N8N.parent), env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", PYTHONUNBUFFERED="1"))
    _schreib(ordner(k) / "lauf_aktiv.json", {"pid": proc.pid, "nr": nr, "start": dt.datetime.now().isoformat(timespec="seconds"), "inputs": [x["id"] for x in (eingaenge or [])]})
    return nr


def lauf_status(k):
    """('läuft' | 'fertig' | 'fehler', Fortschritt 0..1, erledigte Schritte, Protokollende)"""
    a = lauf_aktiv(k)
    if not a:
        return None
    ziel = ordner(k) / "laeufe" / str(a["nr"])
    log = (ziel / "protokoll.txt").read_text(encoding="utf-8", errors="replace") if (ziel / "protokoll.txt").exists() else ""
    erledigt = [n for s, n in zip(SCHRITTE, SCHRITT_NAMEN) if s in log]
    if (ziel / "ergebnis.json").exists():
        if (ziel / "projektakte.json").exists():
            shutil.copy(ziel / "projektakte.json", ordner(k) / "akte.json")
        (ordner(k) / "lauf_aktiv.json").unlink(missing_ok=True)
        alt = entscheidungen(k)
        _schreib(ziel / "entscheidungen_uebernommen.json", alt)
        if (ordner(k) / "berater_texte.json").exists():
            shutil.move(str(ordner(k) / "berater_texte.json"), str(ziel / "berater_fassung_uebernommen.json"))
        speichere_entscheidungen(k, {"vorschlaege": {}, "quellen": {}, "hinweise": {}, "fragen": alt.get("fragen", {})})
        if a.get("inputs"):  # eingearbeitete Inputs vermerken
            l = eingang(k)
            for x in l:
                if x["id"] in a["inputs"]:
                    x["eingearbeitet_in"] = a["nr"]
            _schreib(ordner(k) / "eingang.json", l)
        return "fertig", 1.0, erledigt, log[-1500:]
    lebt = _prozess_lebt(a["pid"])
    if not lebt:
        return "fehler", len(erledigt) / len(SCHRITTE), erledigt, log[-2500:]
    return "läuft", min(0.97, (len(erledigt) + 0.3) / len(SCHRITTE)), erledigt, log[-1500:]


def lauf_verwerfen(k):
    (ordner(k) / "lauf_aktiv.json").unlink(missing_ok=True)


def _prozess_lebt(pid):
    try:
        if os.name == "nt":
            r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
            return str(pid) in r.stdout
        os.kill(pid, 0)
        return True
    except Exception:
        return False


# ---------------- Demo-Projekte aus den letzten Messläufen ----------------
def demo_anlegen():
    """Legt den Testfall FaserKreis (synthetisch) mit ihrem letzten Ergebnis als Projekte an – ohne neuen KI-Lauf."""
    quelle = N8N / "messung" / "stufe4"
    fristen = {"B_runde2_planung": 34}
    angelegt = []
    for fall, tage in fristen.items():
        src = quelle / fall / "lauf1"
        if not (src / "ergebnis.json").exists():
            continue
        e = _lies(src / "ergebnis.json"); roh = _lies(src / "roh_ki_antworten.json", {})
        form = roh.get("form", {})
        sd = {kk: form.get(kk) for kk in ("firma", "standort", "beschaeftigte", "geplante_kosten_eur", "antragsdatum", "projektstart", "laufzeit_monate") if form.get(kk) not in (None, "")}
        if sd.get("standort") == "Rudolstadt":  # fiktiver Testfall: Sitz Rudolstadt
            sd.update(plz="07407", ort="Rudolstadt")
        k = kuerzel_aus(sd.get("firma", fall))
        if (ordner(k) / "projekt.json").exists():
            continue
        speichere_projekt(k, {"stammdaten": sd, "abgabefrist": (dt.date.today() + dt.timedelta(days=tage)).isoformat() if tage else None,
                              "antragsart": "zim_einzelprojekt", "angelegt": dt.date.today().isoformat(), "hinweis": "SYNTHETISCHER Testfall (Demo)"})
        ziel = ordner(k) / "laeufe" / "1"
        shutil.copytree(src, ziel, dirs_exist_ok=True)
        if (src / "projektakte.json").exists():
            shutil.copy(src / "projektakte.json", ordner(k) / "akte.json")
        if form.get("planung"):
            speichere_planung(k, form["planung"])
        angelegt.append(k)
    return angelegt
