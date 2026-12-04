"""Projektmanagement über alle Anträge: wer ist am Zug, worauf warten wir, wie lange dauert ein Antrag – und was lernen wir daraus.

Nur Auswertung vorhandener Projektdaten (keine KI), außer `regeln_ableiten` (eine KI-Anfrage, vom Berater ausgelöst).
Daten je Projekt in projekt.json:  termine, nachgefasst, abschluss {eingereicht_am, ergebnis, ergebnis_am, rueckmeldung, lehren}
Erfahrungsspeicher (alle Projekte): app_daten/erfahrung.json  {regeln: [{id, text, bereich, begruendung, quelle, status, am}]}
"""
import datetime as dt
import json
import os

import projekte as pj

NACHFASSEN_TAGE = 7
ERGEBNISSE = ["offen", "bewilligt", "abgelehnt", "zurückgezogen"]
BEREICHE = ["Teil A – Technik", "Teil B – Markt", "Teil C – Arbeitsplan und Kosten", "Stil und Darstellung", "Förderfähigkeit", "Prozess mit dem Kunden"]


def _tag(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except Exception:  # noqa: BLE001
        return None


def _tage(a, b):
    a, b = _tag(a), _tag(b)
    return max(0, (b - a).days) if a and b else None


def heute():
    return dt.date.today().isoformat()


# ---------------- Status je Projekt ----------------
def ist_abgeschlossen(p):
    return bool(((p or {}).get("abschluss") or {}).get("eingereicht_am"))


def offene_projekte():
    return [k for k in pj.projekte() if not ist_abgeschlossen(pj.projekt(k))]


def abgeschlossene_projekte():
    return [k for k in pj.projekte() if ist_abgeschlossen(pj.projekt(k))]


def kontakte(k):
    """Alle Kontakte mit dem Kunden (Treffen, Telefonat, E-Mail), ältester zuerst."""
    ein = pj.eingang(k)
    if not ein:  # ältere Projekte ohne Input-Seite: Kontakte aus den Ständen der Akte ableiten
        ein = [{"id": r["nr"], "art": "Treffen", "datum": r.get("datum"), "von": "", "text": ", ".join(r.get("neues_material") or []), "eingearbeitet_in": r["nr"]}
               for r in (pj.akte(k) or {}).get("runden", [])]
    return sorted(ein, key=lambda x: (x.get("datum") or "", x.get("id") or 0))


def stichtag(k):
    """Heute – oder der letzte Kontakt, falls er (wie in Testfällen mit erfundenen Daten) in der Zukunft liegt."""
    return max([heute()] + [x["datum"] for x in kontakte(k) if x.get("datum")])


def fragen_mit_wartezeit(k, e=None):
    """Fragen des letzten Standes mit: gestellt am, beantwortet am, Wartezeit in Tagen (offene bis heute)."""
    p = pj.projekt(k) or {}
    a = pj.akte(k) or {}
    runden = {r["nr"]: r.get("datum") for r in a.get("runden", [])}
    angefragt, nachgefasst = p.get("fragen_angefragt") or {}, p.get("nachgefasst") or {}
    out, tag_heute = [], stichtag(k)
    for q in pj.fragen_aktuell(k, e):
        gestellt = (angefragt.get(q["id"]) or {}).get("am") or runden.get(q.get("erstellt_runde"))
        offen = q.get("status") in ("offen", "beim Kunden")
        beim_kunden = offen and (q["id"] in angefragt or q.get("status") == "beim Kunden")
        ende = tag_heute if offen else runden.get(q.get("beantwortet_runde"))
        out.append({**q, "gestellt_am": gestellt, "offen": offen, "beim_kunden": beim_kunden, "wartet_tage": _tage(gestellt, ende),
                    "nachgefasst_am": nachgefasst.get(q["id"])})
    return out


def status(k):
    """Kurzstatus für die Übersicht: wer ist am Zug, nächster Schritt, Frist, Wartezeit."""
    p, l = pj.projekt(k) or {}, pj.laeufe(k)
    e = pj.ergebnis(k) if l else None
    fragen = fragen_mit_wartezeit(k, e) if e else []
    offen = [q for q in fragen if q["offen"]]
    beim_kunden = [q for q in offen if q["beim_kunden"]]
    nicht_gesendet = [q for q in offen if not q["beim_kunden"]]
    aelteste = max([q["wartet_tage"] or 0 for q in beim_kunden] + [0])
    kon = kontakte(k)
    start = (kon[0]["datum"] if kon else None) or p.get("angelegt")
    if pj.lauf_aktiv(k):
        ball, schritt = "App", "Der Co-Pilot arbeitet gerade am Antrag."
    elif not l:
        ball, schritt = "Berater", ("Gesammelten Input einarbeiten (Antrag aktualisieren)." if pj.input_offen(k) else "Ersten Input vom Kunden erfassen.")
    elif pj.input_offen(k):
        ball, schritt = "Berater", f"{len(pj.input_offen(k))} neue Inputs einarbeiten (Antrag aktualisieren)."
    elif nicht_gesendet:
        ball, schritt = "Berater", f"{len(nicht_gesendet)} Fragen an den Kunden senden bzw. auf die Tagesordnung setzen."
    elif beim_kunden:
        ball, schritt = "Kunde", f"Wartet auf Antworten zu {len(beim_kunden)} Fragen" + (f" – älteste seit {aelteste} Tagen." if aelteste else ".")
    else:
        ball, schritt = "Berater", "Keine offenen Fragen – Antrag prüfen und einreichen."
    frist = p.get("abgabefrist")
    return {"k": k, "firma": p.get("stammdaten", {}).get("firma", k), "programm": pj.antragsart_name(p), "stand": len(l), "ball": ball, "schritt": schritt,
            "frist": frist, "tage_bis_frist": pj.tage_bis(frist) if frist else None, "start": start, "dauer_tage": _tage(start, stichtag(k)),
            "fragen_offen": len(offen), "beim_kunden": len(beim_kunden), "nicht_gesendet": len(nicht_gesendet), "aelteste_wartezeit": aelteste,
            "nachfassen": [q for q in beim_kunden if (q["wartet_tage"] or 0) >= NACHFASSEN_TAGE and _tage(q.get("nachgefasst_am"), heute()) not in range(0, NACHFASSEN_TAGE)],
            "termine_offen": [t for t in p.get("termine") or [] if not t.get("erledigt")]}


def offene_punkte_nach_weg(k, e=None):
    """Offene Fragen aufgeteilt: im nächsten Gespräch klären / per E-Mail klären – nach dem Abstimmungsweg des Kunden."""
    p = pj.projekt(k) or {}
    weg = p.get("abstimmung") or "gemischt"
    offen = sorted([q for q in fragen_mit_wartezeit(k, e) if q["offen"]], key=lambda q: (q.get("prioritaet") or 3, q["id"]))
    per_mail = lambda q: weg == "E-Mail" or (weg != "Treffen" and (q.get("prioritaet") or 3) == 1) or bool(q.get("abbildung"))
    return [q for q in offen if not per_mail(q)], [q for q in offen if per_mail(q)]


def erinnerungsmail(firma, name, fragen):
    """Freundliche Erinnerung (Vorlage, keine KI) – der Berater prüft und sendet selbst."""
    zeilen = "\n".join(f"{i + 1}. {q['frage']}" for i, q in enumerate(fragen))
    return (f"Guten Tag{(' ' + name) if name else ''},\n\nfür den Förderantrag der {firma} fehlen uns noch Ihre Rückmeldungen zu folgenden Punkten:\n\n{zeilen}\n\n"
            "Kurze Stichpunkte genügen – gern auch telefonisch. Sobald wir die Angaben haben, arbeiten wir sie in den Antrag ein.\n\nVielen Dank und beste Grüße")


def nachgefasst(k, frage_ids):
    p = pj.projekt(k)
    for i in frage_ids:
        p.setdefault("nachgefasst", {})[i] = heute()
    pj.speichere_projekt(k, p)


# ---------------- Termine ----------------
def termin_hinzufuegen(k, art, datum, mit, thema):
    p = pj.projekt(k)
    liste = p.setdefault("termine", [])
    liste.append({"id": max([t["id"] for t in liste] + [0]) + 1, "art": art, "datum": datum, "mit": mit.strip(), "thema": thema.strip(), "erledigt": False})
    pj.speichere_projekt(k, p)


def termin_setzen(k, nr, erledigt=None, loeschen=False):
    p = pj.projekt(k)
    p["termine"] = [dict(t, erledigt=erledigt if (t["id"] == nr and erledigt is not None) else t.get("erledigt")) for t in p.get("termine") or [] if not (loeschen and t["id"] == nr)]
    pj.speichere_projekt(k, p)


# ---------------- Abschluss ----------------
def einreichen(k, datum):
    p = pj.projekt(k)
    p["abschluss"] = {**(p.get("abschluss") or {}), "eingereicht_am": datum, "ergebnis": (p.get("abschluss") or {}).get("ergebnis") or "offen"}
    pj.speichere_projekt(k, p)


def wieder_oeffnen(k):
    p = pj.projekt(k)
    if p.get("abschluss"):
        p["abschluss"]["eingereicht_am"] = None
    pj.speichere_projekt(k, p)


def abschluss_speichern(k, ergebnis, ergebnis_am, rueckmeldung, lehren):
    p = pj.projekt(k)
    p["abschluss"] = {**(p.get("abschluss") or {}), "ergebnis": ergebnis, "ergebnis_am": ergebnis_am, "rueckmeldung": rueckmeldung.strip(),
                      "lehren": [x.strip() for x in lehren.splitlines() if x.strip()]}
    pj.speichere_projekt(k, p)


# ---------------- Kennzahlen je Antrag ----------------
def zeitanteile(k):
    """Dauer vom ersten Kontakt bis zur Einreichung (bzw. heute), aufgeteilt nach: gewartet auf Kunde / beim Berater / nicht zuordenbar / App.
    Je Abschnitt zwischen zwei Kontakten: bis die Fragen als gesendet vermerkt sind = Berater, danach = Kunde.
    Ohne Vermerk „gesendet“ ist der Abschnitt nicht zuordenbar."""
    p = pj.projekt(k) or {}
    kon = kontakte(k)
    if not kon:
        return None
    ende = (p.get("abschluss") or {}).get("eingereicht_am") or stichtag(k)
    punkte = sorted({x["datum"] for x in kon if x.get("datum")} | {ende})
    punkte = [d for d in punkte if d <= ende] or [ende]
    gesendet = sorted({(v or {}).get("am") for v in (p.get("fragen_angefragt") or {}).values() if (v or {}).get("am")})
    kunde = berater = unklar = 0
    for a, b in zip(punkte, punkte[1:]):
        s = next((g for g in gesendet if a <= g <= b), None)
        letzter = b == ende
        if s:
            berater += _tage(a, s) or 0
            kunde += _tage(s, b) or 0
        elif letzter and not [q for q in fragen_mit_wartezeit(k) if q["offen"]]:
            berater += _tage(a, b) or 0   # nichts mehr offen: Prüfen und Einreichen liegt beim Berater
        else:
            unklar += _tage(a, b) or 0
    app_min = sum(((pj.ergebnis(k, nr) or {}).get("laufzeit_s") or 0) for nr in pj.laeufe(k)) / 60
    return {"gesamt": _tage(punkte[0], ende) or 0, "kunde": kunde, "berater": berater, "unklar": unklar, "app_minuten": round(app_min),
            "start": punkte[0], "ende": ende, "kontakte": len(kon), "staende": len(pj.laeufe(k))}


def antwortzeiten(k):
    """Tage zwischen Frage und Antwort, nur beantwortete Fragen."""
    return [q["wartet_tage"] for q in fragen_mit_wartezeit(k) if not q["offen"] and q.get("status") == "beantwortet" and q["wartet_tage"] is not None]


def statistik(ks):
    """Kennzahlen über mehrere (abgeschlossene) Anträge."""
    z = [(k, zeitanteile(k)) for k in ks]
    z = [(k, x) for k, x in z if x]
    erg = [((pj.projekt(k) or {}).get("abschluss") or {}).get("ergebnis") or "offen" for k in ks]
    entschieden = [x for x in erg if x in ("bewilligt", "abgelehnt")]
    mittel = lambda xs: round(sum(xs) / len(xs), 1) if xs else None
    az = [t for k in ks for t in antwortzeiten(k)]
    summe = lambda f: sum(x[f] for _, x in z)
    return {"anzahl": len(ks), "bewilligt": erg.count("bewilligt"), "abgelehnt": erg.count("abgelehnt"), "offen": erg.count("offen"),
            "erfolgsquote": round(100 * erg.count("bewilligt") / len(entschieden)) if entschieden else None,
            "dauer_tage": mittel([x["gesamt"] for _, x in z]), "staende": mittel([x["staende"] for _, x in z]), "kontakte": mittel([x["kontakte"] for _, x in z]),
            "antwortzeit_kunde": mittel(az), "app_minuten": mittel([x["app_minuten"] for _, x in z]),
            "anteile": {f: summe(f) for f in ("kunde", "berater", "unklar")}, "gesamt_tage": summe("gesamt")}


# ---------------- Erfahrungsspeicher: die App lernt dazu ----------------
def _erf_pfad():
    return pj.DATEN.parent / "erfahrung.json"


def erfahrung():
    try:
        return json.loads(_erf_pfad().read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {"regeln": []}


def _erf_speichern(d):
    _erf_pfad().write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def regel_hinzufuegen(text, bereich, begruendung="", quelle="Berater", status="aktiv"):
    d = erfahrung()
    d["regeln"].append({"id": max([r["id"] for r in d["regeln"]] + [0]) + 1, "text": text.strip(), "bereich": bereich, "begruendung": begruendung.strip(),
                        "quelle": quelle, "status": status, "am": heute()})
    _erf_speichern(d)


def regel_status(nr, status):
    d = erfahrung()
    if status == "löschen":
        d["regeln"] = [r for r in d["regeln"] if r["id"] != nr]
    else:
        for r in d["regeln"]:
            if r["id"] == nr:
                r["status"] = status
    _erf_speichern(d)


def hausregeln_text():
    """Aktive Regeln als Text für die Agenten (bei jedem Lauf, in allen Projekten)."""
    aktiv = [r for r in erfahrung()["regeln"] if r.get("status") == "aktiv"]
    return "\n".join(f"- [{r['bereich']}] {r['text']}" for r in aktiv)


def rohmaterial():
    """Alles, woraus die App lernen kann: Bescheide und Rückmeldungen der Prüfer, Lehren, Urteile und Korrekturen der Berater."""
    teile = []
    for k in pj.projekte():
        p = pj.projekt(k) or {}
        ab, firma = p.get("abschluss") or {}, p.get("stammdaten", {}).get("firma", k)
        z = []
        if ab.get("eingereicht_am"):
            z.append(f"Ergebnis: {ab.get('ergebnis', 'offen')}")
        if ab.get("rueckmeldung"):
            z.append("Rückmeldung der Prüfer: " + ab["rueckmeldung"])
        z += ["Lehre des Beraters: " + x for x in ab.get("lehren") or []]
        if (p.get("berater_urteil") or {}).get("notiz"):
            z.append("Urteil des Beraters zur Fassung: " + p["berater_urteil"]["notiz"])
        ent = pj.entscheidungen(k) or {}
        for v in (ent.get("vorschlaege") or {}).values():
            if v.get("status") in ("geändert", "abgelehnt"):
                z.append(f"Vorschlag der KI {v['status']} ({v.get('abschnitt', '')}): „{str(v.get('satz', ''))[:220]}“" + (f" → Berater: „{v['text'][:220]}“" if v.get("text") else ""))
        bt = pj.berater_texte(k) or {}
        if bt:
            z.append("Vom Berater selbst umgeschriebene Abschnitte: " + ", ".join(sorted(bt)))
        if z:
            teile.append(f"### Antrag {firma}\n" + "\n".join("- " + x for x in z))
    return "\n\n".join(teile)


def regeln_ableiten():
    """EINE KI-Anfrage (vom Berater ausgelöst): aus dem gesammelten Material Regel-Vorschläge ableiten. Sie gelten erst nach Freigabe."""
    material = rohmaterial()
    if not material.strip():
        return 0, "Noch kein Material – erst Ergebnisse, Rückmeldungen oder Lehren zu Anträgen erfassen."
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(pj.N8N.parent / ".env", override=True)
    cfg = json.loads((pj.N8N / "model_config.json").read_text(encoding="utf-8"))["reviewer"]
    vorhandene = "\n".join("- " + r["text"] for r in erfahrung()["regeln"] if r.get("status") != "verworfen") or "–"
    schema = {"type": "json_schema", "json_schema": {"name": "regeln", "strict": True, "schema": {
        "type": "object", "additionalProperties": False, "required": ["regeln"],
        "properties": {"regeln": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["text", "bereich", "begruendung"],
                                                             "properties": {"text": {"type": "string"}, "bereich": {"type": "string", "enum": BEREICHE},
                                                                            "begruendung": {"type": "string"}}}}}}}}
    system = ("Du hilfst einer Fördermittelberatung, aus Erfahrung zu lernen. Du bekommst Material aus früheren Förderanträgen: Ergebnisse, Rückmeldungen der Prüfer, "
              "Lehren und Korrekturen der Berater. Leite daraus höchstens 6 allgemeine Arbeitsregeln für künftige Anträge ab.\n"
              "- Jede Regel ist eine konkrete Handlungsanweisung für das Schreiben oder Prüfen eines Antrags (ein Satz, Sie-freie Befehlsform).\n"
              "- Allgemein formulieren: keine Firmennamen, keine Projektdetails, keine Zahlen einzelner Kunden.\n"
              "- Nur Regeln, die das Material wirklich stützt; in begruendung kurz sagen, worauf sie beruht (z. B. „Ablehnung wegen …“, „Berater hat zweimal … gestrichen“). "
              "Ein Einzelfall ist ein Hinweis, kein Beweis – dann in der Begründung so benennen.\n"
              "- Keine Regel, die zu unwahren Angaben oder zum Aufblähen von Kosten führt.\n"
              "- Bereits vorhandene Regeln nicht wiederholen.\nAntworte ausschließlich im JSON-Format.")
    r = OpenAI(timeout=120, max_retries=2, api_key=os.getenv("OPENAI_API_KEY")).chat.completions.create(
        model=cfg["model"], reasoning_effort="medium", response_format=schema,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": "VORHANDENE REGELN:\n" + vorhandene + "\n\nMATERIAL:\n" + material[:24000]}])
    neu = json.loads(r.choices[0].message.content).get("regeln", [])
    for x in neu:
        regel_hinzufuegen(x["text"], x["bereich"], x["begruendung"], quelle="aus Erfahrung abgeleitet", status="vorgeschlagen")
    return len(neu), ""
