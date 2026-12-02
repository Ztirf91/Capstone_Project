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
            "notizen": ein.get("notizen", ""), "antworten": ein.get("antworten_runde2", ""),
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
        if v.get("status") == "bestätigt":
            zeilen.append("Vom Kunden bestätigt: " + v["satz"])
        elif v.get("status") == "geändert" and v.get("text", "").strip():
            zeilen.append("Vom Kunden korrigiert (statt des Vorschlags „" + v["satz"] + "“): " + v["text"].strip())
        elif v.get("status") == "abgelehnt":
            zeilen.append("Vom Kunden verworfen, bitte nicht erneut vorschlagen: " + v["satz"])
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
    r = subprocess.run(["node", str(N8N / "n8n_sim.js")], input=json.dumps({"cmd": "code", "form": roh["form"], "antworten": roh["antworten"]}, ensure_ascii=False),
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
    return l[-1]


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


def starte_lauf(k, datum, notizen, antworten, unterlagen, quellen_text):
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
    _schreib(ziel / "eingabe.json", fall)
    befehl = [sys.executable, str(N8N / "run_copilot.py"), "--fall", str(ziel / "eingabe.json"), "--out", str(ziel), "--datum", datum]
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
    proc = subprocess.Popen(befehl, stdout=log, stderr=subprocess.STDOUT, cwd=str(N8N.parent), env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1"))
    _schreib(ordner(k) / "lauf_aktiv.json", {"pid": proc.pid, "nr": nr, "start": dt.datetime.now().isoformat(timespec="seconds")})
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
