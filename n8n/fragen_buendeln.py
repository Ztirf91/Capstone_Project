"""Fragen an den Kunden bündeln (nach der Belegprüfung eines Laufs).

Die Agenten stellen Fragen unabhängig voneinander; dabei entstehen gleichbedeutende Fragen („Welcher Messwert für die
Restmatrix …“ / „Welche Messmethode für Restmatrix und Faserlänge …“) oder Fragen, die der Kunde schon beantwortet hat.
Eine kurze KI-Anfrage erkennt das; der Prüfcode setzt es deterministisch um (Formularfeld fragen_buendelung).
"""
import json
import re

SYSTEM = """Du bist Projektassistent in einer Förderberatung. Du bekommst die Fragen an den Kunden: neue Fragen dieses Laufs, bereits offene Fragen aus früheren Kontakten und schon beantwortete Fragen mit Antwort.

AUFGABE
1. gruppen: Fasse Fragen zusammen, die im Kern dasselbe vom Kunden wissen wollen – eine Antwort würde alle erledigen. Mindestens eine Frage der Gruppe muss neu sein.
   - ids: die Frage-Nummern; die ERSTE ist die, die bleibt – bevorzugt eine bereits offene Frage (sie wurde dem Kunden schon gestellt).
   - text: eine klare, kundenfreundliche Frage in Sie-Form, die alle Aspekte der Gruppe enthält. Keine internen Begriffe wie „Platzhalter“, „Abschnitt B4“ oder „Antrag“-Jargon.
   - Bündele großzügig nach GEGENSTAND: Fragen zur selben Messgröße, zum selben Ziel, zur selben Zahl oder zum selben Nachweis gehören zusammen, auch wenn sie verschiedene Teilaspekte erfragen (z. B. Messwert, Prüfmethode und Grenzwert derselben Größe). Die gebündelte Frage enthält dann alle Teilaspekte.
   - Fragen zu verschiedenen Gegenständen getrennt lassen.
2. bereits_beantwortet: neue Fragen, die durch eine vorhandene Antwort des Kunden schon vollständig beantwortet sind (nicht nur teilweise). Je Eintrag id und durch (Nummer der beantworteten Frage).
Antworte ausschließlich im JSON-Format."""

SCHEMA = {"type": "json_schema", "json_schema": {"name": "fragen", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": ["gruppen", "bereits_beantwortet"],
    "properties": {
        "gruppen": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["ids", "text"],
                                               "properties": {"ids": {"type": "array", "items": {"type": "string"}}, "text": {"type": "string"}}}},
        "bereits_beantwortet": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["id", "durch"],
                                                           "properties": {"id": {"type": "string"}, "durch": {"type": "string"}}}}}}}}


def buendeln(client, cfg, ergebnis):
    """ergebnis = json des Prüfcodes. → (fragen_buendelung für das Formular oder None, Bericht als Text)"""
    akte = ergebnis.get("projektakte") or {}
    runde = (ergebnis.get("projektmanagement") or {}).get("runde")
    fragen = akte.get("fragen") or []
    neu = [q for q in fragen if q.get("erstellt_runde") == runde and q.get("status") == "offen" and not q.get("abbildung")]  # Abbildungs-Anfragen nie bündeln
    if not neu:
        return None, "keine neuen Fragen"
    offen = [q for q in fragen if q.get("status") in ("offen", "beim Kunden") and q.get("erstellt_runde") != runde]
    beantw = [q for q in fragen if q.get("status") == "beantwortet"]
    zeile = lambda q, extra="": f"{q['id']}: {q['frage']}{extra}"
    inhalt = ("NEUE FRAGEN:\n" + "\n".join(zeile(q) for q in neu)
              + "\n\nBEREITS OFFENE FRAGEN:\n" + ("\n".join(zeile(q) for q in offen) or "–")
              + "\n\nBEANTWORTETE FRAGEN:\n" + ("\n".join(zeile(q, " → Antwort: " + str(q.get("antwort", ""))[:300]) for q in beantw) or "–"))
    r = client.chat.completions.create(model=cfg["model"], reasoning_effort=cfg["reasoning_effort"], response_format=SCHEMA,
                                       messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": inhalt}])
    j = json.loads(r.choices[0].message.content)
    text = {q["id"]: q["frage"] for q in fragen}
    neu_ids = {q["id"] for q in neu}
    gruppen = [{"mitglieder": [text[i] for i in g["ids"] if i in text], "text": g["text"]} for g in j.get("gruppen", [])
               if len([i for i in g["ids"] if i in text]) >= 2 and any(i in neu_ids for i in g["ids"])]
    beantwortet = [text[b["id"]] for b in j.get("bereits_beantwortet", []) if b["id"] in neu_ids]
    if not gruppen and not beantwortet:
        return None, "keine Doppelungen"
    bericht = "; ".join("+".join(g["ids"]) for g in j.get("gruppen", []) if len(g["ids"]) >= 2) + (f" | schon beantwortet: {', '.join(b['id'] + '←' + b['durch'] for b in j.get('bereits_beantwortet', []))}" if beantwortet else "")
    return {"gruppen": gruppen, "bereits_beantwortet": beantwortet}, bericht


# ---------------------------------------------------------------------------------------------------------------
# Abgleich: Welche offenen Fragen beantworten die neuen Inputs (Gesprächsnotizen, Mails) – auch ohne Zuordnung?
# Gespräche folgen der Fragenliste als Leitfaden; eine Notiz beantwortet viele Fragen, manche nur teilweise.
SYSTEM_ABGLEICH = """Du bist Projektassistent in einer Förderberatung. Du bekommst die offenen Fragen an den Kunden und die neuen Inputs des Kunden (Gesprächsnotizen, Telefonnotizen, E-Mails). Die Fragen dienten als Leitfaden; die Antworten stehen verstreut im Text und sind keiner Frage zugeordnet.

AUFGABE: Prüfe JEDE Frage.
- status "beantwortet": Der Input beantwortet die Frage vollständig.
- status "teilweise": Ein Teil ist beantwortet, ein Teil fehlt noch (z. B. ein Wert genannt, ein anderer ausdrücklich offen). rest_frage: eine kurze, kundenfreundliche Frage in Sie-Form NUR nach dem Fehlenden.
- status "offen": nichts Verwertbares, nur angekündigt („schicke ich nach“, „rechne ich durch“) oder nicht besprochen.
- fundstelle: bei beantwortet/teilweise die Textstelle WÖRTLICH aus dem Input (eine oder mehrere Zeilen, unverändert kopiert, mehrere Stellen mit " … " getrennt). Bei offen leer.
- dok: die Dokument-Nummer des Inputs (z. B. N2).
Streng sein: Eine Absicht oder Ankündigung ist keine Antwort. Lieber "teilweise" als "beantwortet", wenn etwas fehlt.
REST-FRAGE: Sie fragt nur nach dem, was die URSPRÜNGLICHE Frage wissen wollte und was noch fehlt – nichts Neues. Sie fragt nur nach Dingen, die allein der Kunde weiß.
Was die Beratung selbst berechnet oder festlegt, wird NIE gefragt: Höhe des Eigenanteils, Fördersatz, Förderquote, Zuwendung, förderfähige Kosten, Aufteilung der Kosten auf Kostenarten. Hat der Kunde gesagt, WIE er den Eigenanteil trägt (z. B. aus Eigenmitteln, mit Bankbestätigung), ist dieser Teil beantwortet.
Fehlt nichts mehr, was der Kunde liefern muss, ist der Status "beantwortet".
Antworte ausschließlich im JSON-Format."""

SCHEMA_ABGLEICH = {"type": "json_schema", "json_schema": {"name": "abgleich", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": ["fragen"],
    "properties": {"fragen": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                                         "required": ["id", "status", "fundstelle", "dok", "rest_frage"],
                                                         "properties": {"id": {"type": "string"},
                                                                        "status": {"type": "string", "enum": ["beantwortet", "teilweise", "offen"]},
                                                                        "fundstelle": {"type": "string"}, "dok": {"type": "string"},
                                                                        "rest_frage": {"type": "string"}}}}}}}}


def _kern_mit_index(t):
    """Nur Buchstaben und Ziffern (klein) + Position jedes Zeichens im Original.
    Übersteht Zeilenumbrüche, Aufzählungszeichen, Anführungszeichen und Leerzeichen-Fehler aus PDFs („T ag“)."""
    kern, pos = [], []
    for i, c in enumerate(str(t or "")):
        if c.isalnum():
            kern.append(c.lower())
            pos.append(i)
    return "".join(kern), pos


def _finden(teil, text, kern, pos):
    """Sucht eine Fundstelle tolerant im Input → Ausschnitt aus dem ORIGINAL (nie der Wortlaut der KI) oder ''."""
    import difflib
    k = _kern_mit_index(teil)[0]
    if len(k) < 6 or not kern:
        return ""
    i = kern.find(k)
    n = len(k)
    if i < 0:  # nicht zusammenhängend gefunden: längstes gemeinsames Stück muss den Großteil abdecken
        m = difflib.SequenceMatcher(None, kern, k, autojunk=False).find_longest_match(0, len(kern), 0, len(k))
        if m.size < max(12, 0.6 * len(k)):
            return ""
        i, n = m.a, m.size
    return re.sub(r"\s+", " ", text[pos[i]:pos[i + n - 1] + 1]).strip()


BERATER_RECHNET = re.compile(r"(wie hoch|in welcher höhe|welche[rn]? (betrag|höhe|anteil))[^?]*(eigenanteil|fördersatz|förderquote|zuwendung|fördersumme|förderfähige[nr]? kosten)", re.I)


def abgleichen(client, cfg, ergebnis):
    """→ (fragen_abgleich für das Formular oder None, Bericht). Fundstellen prüft der Code: nur was im Input des Kunden steht, zählt (tolerant gegenüber Zeilenumbrüchen und Aufzählungszeichen)."""
    runde = (ergebnis.get("projektmanagement") or {}).get("runde")
    docs = [d for d in ergebnis.get("dokumente") or [] if d.get("runde") == runde and str(d.get("id", "")).startswith(("N", "U"))]
    fragen = [q for q in (ergebnis.get("projektakte") or {}).get("fragen") or []
              if q.get("status") in ("offen", "beim Kunden") and (q.get("erstellt_runde") or 0) < (runde or 0)]
    if not docs or not fragen:
        return None, "nichts abzugleichen"
    inhalt = ("OFFENE FRAGEN:\n" + "\n".join(f"{q['id']}: {q['frage']}" for q in fragen)
              + "\n\nNEUE INPUTS DES KUNDEN:\n" + "\n\n".join(f"[{d['id']}] {d.get('titel', '')}\n{d.get('text', '')}" for d in docs))
    r = client.chat.completions.create(model=cfg["model"], reasoning_effort=cfg["reasoning_effort"], response_format=SCHEMA_ABGLEICH,
                                       messages=[{"role": "system", "content": SYSTEM_ABGLEICH}, {"role": "user", "content": inhalt}])
    j = json.loads(r.choices[0].message.content)
    ids = {q["id"] for q in fragen}
    texte = {d["id"]: str(d.get("text") or "") for d in docs}
    kerne = {i: _kern_mit_index(t) for i, t in texte.items()}
    aus, zaehl, verworfen = [], {"beantwortet": 0, "teilweise": 0, "verworfen": 0}, []
    for x in j.get("fragen", []):
        if x["id"] not in ids or x["status"] == "offen":
            continue
        # Antworten stehen oft über mehrere Zeilen oder Aufzählungspunkte: jede Zeile einzeln suchen
        teile = [t for t in re.split(r"…|\.\.\.|\n", str(x["fundstelle"])) if len(_kern_mit_index(t)[0]) >= 6]
        beste, bestes_dok, anteil = [], "", 0.0
        gesamt = sum(len(_kern_mit_index(t)[0]) for t in teile) or 1
        for dok_id in ([x["dok"]] if x["dok"] in texte else []) + [i for i in texte if i != x["dok"]]:
            funde = [f for f in (_finden(t, texte[dok_id], *kerne[dok_id]) for t in teile) if f]
            a = sum(len(_kern_mit_index(f)[0]) for f in funde) / gesamt
            if a > anteil:
                beste, bestes_dok, anteil = funde, dok_id, a
        if not beste or anteil < 0.6:  # der Großteil muss im Input des Kunden stehen, sonst nicht verwenden
            zaehl["verworfen"] += 1
            verworfen.append(x["id"])
            continue
        # Rest-Fragen nach Werten, die die Beratung selbst rechnet, sind keine offenen Punkte beim Kunden
        if x["status"] == "teilweise" and (not str(x["rest_frage"]).strip() or BERATER_RECHNET.search(x["rest_frage"])):
            x["status"] = "beantwortet"
        aus.append({"id": x["id"], "status": x["status"], "fundstelle": " … ".join(dict.fromkeys(beste)), "dok": bestes_dok,
                    "rest_frage": x["rest_frage"] if x["status"] == "teilweise" else ""})
        zaehl[x["status"]] += 1
    bericht = f"{zaehl['beantwortet']} beantwortet, {zaehl['teilweise']} teilweise, {zaehl['verworfen']} ohne Fundstelle im Input verworfen" + (f" ({', '.join(verworfen)})" if verworfen else "")
    return ({"fragen": aus} if aus else None), bericht
