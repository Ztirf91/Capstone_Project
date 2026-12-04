"""Baut Glasbox MVP v1: ZIM-Co-Pilot expert-backed (Blege/Grantific-inspiriert).

  Formular (M,N1,U1[,N2]) -> KB -> Analyst -> Strategy -> Fachexperte (Teil A + C) + Marktanalyst (Teil B) -> Reviewer -> Editor
           -> Code: Belegprüfung + Word + Beraterblatt (Gates A–D) -> Ergebnisseite

Program Knowledge: knowledge/program/ … Project Knowledge: nur Formular.
Aufruf: python n8n/build_workflow.py  -> workflow.json
"""
import json
import re
import uuid
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
P = HERE / "knowledge" / "program"
rd = lambda p: (HERE / p).read_text(encoding="utf-8")
cfg = json.loads(rd("model_config.json"))
schema = json.loads((P / "zim_application_schema.json").read_text(encoding="utf-8"))
VERTRAUEN = json.loads((P / "vertrauenswuerdige_quellen.json").read_text(encoding="utf-8"))
# Websuche offen für seriöse Quellen; Einordnung und Sperrliste prüft der Code (recherche.js)
RULES = (P / "zim_rules.md").read_text(encoding="utf-8")
CRITERIA = (P / "zim_reviewer_criteria.md").read_text(encoding="utf-8")
POLICY = (P / "evidence_policy.md").read_text(encoding="utf-8")
MUSTER = (P / "antragsmuster.md").read_text(encoding="utf-8")
RESEARCH = (P / "research_sources.md").read_text(encoding="utf-8")
ids = [a["id"] for a in schema["abschnitte"]]
SCHEMA_TXT = ("\n".join(f'{a["id"]} {a["titel"]} – Umfang: {a.get("umfang_woerter", "")} Wörter – Leitfragen: {" | ".join(a["leitfragen"])} – Argumentation: {"; ".join(a["argumentation"])}' for a in schema["abschnitte"])
              + "\nHinweis zum Umfang: " + schema.get("umfang_hinweis", ""))


def prompt(name):
    return (rd("prompts/" + name).replace("{{RULES}}", RULES).replace("{{SCHEMA}}", SCHEMA_TXT)
            .replace("{{CRITERIA}}", CRITERIA).replace("{{POLICY}}", POLICY).replace("{{RESEARCH}}", RESEARCH).replace("{{MUSTER}}", MUSTER))


O = lambda props: {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}
s = {"type": "string"}
E = lambda *v: {"type": "string", "enum": list(v)}
DOK = s  # Dokument-ID (M, N1…, U1…, R1, K, P) – Existenz prüft der Code
DOKX = s  # wie DOK, zusätzlich "–" für Erklärung/Ableitung/Zur Bestätigung  # "–" = Erklärung/Ableitung/Zur Bestätigung ohne eigenes Zitat
HERKUNFT = E("Kundenangabe", "Quelle", "Ableitung", "Erklärung", "Zur Bestätigung")
FRAGE = O({"frage": s, "adressat": E("Kunde: Entwicklung/Technik", "Kunde: Geschäftsführung", "Recherche", "Entscheidung Berater"),
           "prioritaet": {"type": "integer", "enum": [1, 2, 3]}, "warum": s, "abschnitte": {"type": "array", "items": E(*ids)}})
ENTWURF = {
    "kopf": O({"vorhabentitel": s, "akronym": s}),
    "abschnitte": {"type": "array", "items": O({
        "id": E(*ids), "text": s,
        "aussagen": {"type": "array", "items": O({"satz": s, "herkunft": HERKUNFT, "quelle_dok": DOKX, "zitat": s, "basis": {"type": "array", "items": s},
                                                 "art": E("Stammdaten", "Kundenangabe", "eigene Vorarbeit", "Einschätzung des Kunden", "Rechnung", "Erklärung", "Ableitung", "Vorschlag Unternehmensplan")})},
        "annahmen": {"type": "array", "items": O({"annahme": s, "rueckfrage": s})},
        "vorschlaege": {"type": "array", "items": O({"text": s})}})},
    "kalkulation": O({
        "personal": {"type": "array", "items": O({"rolle": s, "personenmonate": {"type": ["number", "null"]}, "quelle_dok": DOK, "zitat": s})},
        "auftraege": {"type": "array", "items": O({"auftragnehmer": s, "betrag_eur": {"type": ["number", "null"]}, "quelle_dok": DOK, "zitat": s})}}),
}
SA = O({
    "suchanfragen": {"type": "array", "items": O({"anfrage": s, "gesuchte_kennzahl": s, "zweck": s, "bereich": E("Technik", "Markt"), "abschnitte": {"type": "array", "items": E(*ids)}})},
    "steckbrief": {"type": "array", "items": O({"art": E("Ausgangslage", "Ziel", "Zielwert", "Ansatz", "Tätigkeit", "Anwendung", "Abgrenzung"), "inhalt": s, "quelle_dok": DOK, "zitat": s})},
    "foerderfaehigkeit": O({"einschaetzung": E("voraussichtlich förderfähig", "unklar", "kritisch"), "begruendung": s,
                            "kriterien": {"type": "array", "items": O({"kriterium": s, "status": E("erfüllt", "unklar", "nicht erfüllt"), "begruendung": s, "fundstelle": s})}}),
    "fakten": {"type": "array", "items": O({"abschnitt_id": E(*ids), "aussage": s, "quelle_dok": DOK, "zitat": s})},
    "luecken": {"type": "array", "items": O({"abschnitt_id": E(*ids), "was_fehlt": s, "adresse": E("kunde", "recherche", "berater")})},
    "spannungen": {"type": "array", "items": O({"aussage": s, "abschnitt_id": E(*ids), "warum_foerderung": s, "hypothese_blatt": s})},
    "widersprueche": {"type": "array", "items": s},
    "fragen": {"type": "array", "items": FRAGE}})
SRES = O({
    "suchplan": {"type": "array", "items": O({"anfrage": s, "quelle_vorschlag": E("Espacenet", "OpenAlex", "CORDIS", "UBA", "RDRWind", "Marktstammdatenregister", "Sonstige"),
                                              "abschnitte": {"type": "array", "items": E(*ids)}})},
    "vergleich_stand_technik": {"type": "array", "items": O({"name_oder_ansatz": s, "parameter": s, "grenze_oder_wert": s,
                                                             "quelle_url_oder_hinweis": s, "status": E("ungeprüft"), "abschnitt": E(*ids)})},
    "markt_bedarf": {"type": "array", "items": O({"hinweis": s, "quelle_hinweis": s, "status": E("ungeprüft"), "abschnitte": {"type": "array", "items": E(*ids)}})},
    "fragen_an_berater": {"type": "array", "items": s},
    "hinweis": s})
SFX = O({**ENTWURF,
    "fachdossier": {"type": "array", "items": O({"thema": s, "erklaerung": s, "abschnitte": {"type": "array", "items": E(*ids)},
                                                 "sicherheit": E("gesichertes Grundlagenwissen", "Literatur nötig", "Einschätzung"), "suchbegriffe": s})},
    "suchplan": SRES["properties"]["suchplan"],
    "vergleich_stand_technik": SRES["properties"]["vergleich_stand_technik"],
    "fachfragen": {"type": "array", "items": FRAGE},
    "fragen_an_berater": {"type": "array", "items": s},
    "abbildungen": {"type": "array", "items": O({"abschnitt_id": E(*ids), "was": s, "warum": s, "anfrage_an_kunde": s})},
    "arbeitsplan_vorschlag": {"type": "array", "items": O({"id": s, "titel": s, "start_monat": {"type": ["integer", "null"]}, "ende_monat": {"type": ["integer", "null"]}, "ziel": s,
                                                           "taetigkeiten": {"type": "array", "items": s}, "meilensteine": {"type": "array", "items": O({"monat": {"type": ["integer", "null"]}, "text": s})},
                                                           "personal": {"type": "array", "items": O({"rolle": s, "name": s, "qualifikation": s, "pm": {"type": ["number", "null"]}})}})},
    "kostenvorschlaege": {"type": "array", "items": O({"ap": s, "kategorie": E("material", "geraet", "reise", "sonstige", "auftrag"), "bezeichnung": s,
                                                       "betrag_eur": {"type": ["number", "null"]}, "herleitung": s, "herkunft": E("Kundenangabe", "Vorschlag")})},
    "hinweis": s})
VARIABLE = O({"name": s, "wert": {"type": ["number", "null"]}, "einheit": s, "herkunft": E("Kundenangabe", "Quelle", "Annahme"), "quelle_dok": DOKX, "zitat": s, "begruendung": s})
RECHNUNG = {"type": "array", "items": O({"id": s, "abschnitt_id": E(*ids), "beschreibung": s, "formel": s,
                                          "variablen": {"type": "array", "items": VARIABLE}, "ergebnis_einheit": s})}
SFX["properties"]["rechnungen"] = RECHNUNG
SFX["required"] = list(SFX["properties"])
SMA = O({
    "abschnitte": ENTWURF["abschnitte"],
    "rechnungen": RECHNUNG,
    "recherche_bedarf": {"type": "array", "items": O({"frage": s, "quelle_vorschlag": s, "abschnitte": {"type": "array", "items": E(*ids)}})},
    "abbildungen": {"type": "array", "items": O({"abschnitt_id": E(*ids), "was": s, "warum": s, "suchbegriffe": s})},
    "marktfragen": {"type": "array", "items": FRAGE}})
SWEB = O({"fundstellen": {"type": "array", "items": O({"url": s, "titel": s, "institution": s, "jahr": s, "zitat": s, "aussage": s,
                                                     "zu_frage": s, "bereich": E("Technik", "Markt"), "abschnitte": {"type": "array", "items": E(*ids)},
                                                     "bild_url": s, "lizenz": s})}})
SSTR = O({
    "foerderstory": s,
    "plan": {"type": "array", "items": O({"abschnitt_id": E(*ids), "behauptung": s, "kriterium": s,
                                          "beleg_status": E("vorhanden", "kunde", "recherche", "berater"), "wenn_fehlt": s})},
    "spannungen_strategie": {"type": "array", "items": O({"aussage": s, "abschnitt_id": E(*ids), "empfehlung": s, "hypothese": s})},
    "prioritaeten_berater": {"type": "array", "items": s},
    "gate_a_checkliste": {"type": "array", "items": s}})
SW = O(ENTWURF)
SR = O({
    "bewertung": {"type": "array", "items": O({"kriterium": E("Innovationshöhe", "Technisches Risiko", "Stand der Technik", "Zielparameter", "Lösungsweg & Arbeitsplan", "Wirtschaftliche Verwertung", "Förderkonformität"),
                                               "note": E("stark", "ausreichend", "schwach", "fehlt"), "begruendung": s})},
    "einwaende": {"type": "array", "items": O({"abschnitt_id": E(*ids), "textstelle": s,
        "kategorie": E("Beleg trägt Aussage nicht", "unbelegter Schluss", "schwaches Innovationsargument", "technisches Risiko unzureichend", "Widerspruch", "Warnsignal Förderfähigkeit", "fehlende Information", "fachlich fragwürdige Erklärung", "Füllsatz ohne Information"),
        "einwand": s, "verbesserung": s, "fundstelle": s})},
    "fragen": {"type": "array", "items": FRAGE},
    "projekttreue": {"type": "array", "items": O({"abschnitt_id": E(*ids), "textstelle": s, "art": E("neues Ziel oder Zielwert", "neues Verfahren, Werkstoff oder neue Tätigkeit", "sonstige Abweichung"), "abweichung": s})},
    "menschliches_urteil": {"type": "array", "items": s}})
SE = O({**ENTWURF, "aenderungen": {"type": "array", "items": O({"abschnitt_id": E(*ids), "was": s})}})
rf = lambda name, sch: {"type": "json_schema", "json_schema": {"name": name, "strict": True, "schema": sch}}

# Projektwissen -> Dokumente M / N1 / N2 (Runde 2) / R1 (Gate-B-Freigabe) / U1
# Dokumente (M, N…, U…, R1, P) baut der Code-Knoten "Projektakte" (projektakte.js) – über beliebig viele Treffen
FORM = "$('Projektakte').first().json.form"
PROJEKT_A = "'PROJECT KNOWLEDGE (einzige Quelle für Projektfakten; Dokumente aus allen bisherigen Treffen):\\n\\n' + $('Projektakte').first().json.dokumente.map(d => '### Dokument ' + d.id + ' – ' + d.titel + '\\n' + d.text).join('\\n\\n')"
# Erfahrungsregeln der Beratung (aus Bescheiden und Berater-Feedback, vom Berater freigegeben) – stehen vor dem Projektwissen jedes Agenten
HAUSREGELN = ("(($('Unterlagen eingeben').first().json.hausregeln || '').trim() ? 'ERFAHRUNGSREGELN DER BERATUNG (aus früheren Anträgen und Bescheiden, vom Berater freigegeben – beachten; "
              "sie ersetzen keine Belege und erlauben keine unwahren Angaben):\\n' + $('Unterlagen eingeben').first().json.hausregeln + '\\n\\n=====\\n' : '') + ")
PROJEKT = HAUSREGELN + "'PROJECT KNOWLEDGE (einzige Quelle für Projektfakten; Dokumente aus allen bisherigen Treffen):\\n\\n' + $('Recherche (Quellenprüfung)').first().json.dokumente.map(d => '### Dokument ' + d.id + ' – ' + d.titel + '\\n' + d.text).join('\\n\\n')"
PROJEKT_N = HAUSREGELN + "'PROJECT KNOWLEDGE (einzige Quelle für Projektfakten; Dokumente aus allen bisherigen Treffen, inkl. Nachrecherche):\\n\\n' + $('Nachrecherche (Quellenprüfung)').first().json.dokumente.map(d => '### Dokument ' + d.id + ' – ' + d.titel + '\\n' + d.text).join('\\n\\n')"
INHALT = lambda node: "$('" + node + "').first().json.choices[0].message.content"
LUECKEN = ("'LÜCKEN AUS DEM ENTWURF (nur mit externen Quellen zu schließen):\\n' + JSON.stringify((JSON.parse(" + INHALT("KI 2b · Marktanalyst") + ").recherche_bedarf || [])"
           ".map(r => ({ luecke: r.frage, suchhinweis: r.quelle_vorschlag, abschnitte: r.abschnitte }))"
           ".concat((JSON.parse(" + INHALT("KI 2a · Fachexperte") + ").fachdossier || []).filter(f => f.sicherheit === 'Literatur nötig')"
           ".map(f => ({ luecke: f.thema + ': ' + f.erklaerung, suchhinweis: f.suchbegriffe, abschnitte: f.abschnitte }))))"
           " + '\\n\\nABBILDUNGEN FÜR TEIL B (PFLICHT: je Grafik eine Seite liefern, auf der sie eingebettet ist – zu_frage beginnt mit ABBILDUNG:, Bildunterschrift wörtlich als zitat):\\n' + JSON.stringify((JSON.parse(" + INHALT("KI 2b · Marktanalyst") + ").abbildungen || []).map(b => ({ abbildung: b.was, abschnitt: b.abschnitt_id, warum: b.warum, suchbegriffe: b.suchbegriffe })))"
           " + '\\n\\nBEREITS VORHANDENE QUELLEN (nicht erneut liefern):\\n' + ($('Recherche (Quellenprüfung)').first().json.kandidaten || []).map(k => k.link).join('\\n')")
MERGED = ("(() => { const f = JSON.parse(" + INHALT("KI 2a · Fachexperte") + "); const m = JSON.parse(" + INHALT("KI 2b · Marktanalyst") + ");"
          " const b = (m.abschnitte || []).filter(a => /^B/.test(a.id)); return { kopf: f.kopf, kalkulation: f.kalkulation,"
          " abschnitte: (f.abschnitte || []).filter(a => !/^B/.test(a.id)).concat(b) }; })()")
ENTWURF_TXT = ("(" + MERGED + ").abschnitte.map(a => '## ' + a.id + '\\nENTWURFSTEXT: ' + a.text + '\\nBELEGE:\\n' + "
               "a.aussagen.map(x => '- ' + x.satz + ' | Herkunft: ' + x.herkunft + ' | Quelle ' + x.quelle_dok + ', Zitat: ' + x.zitat).join('\\n')).join('\\n\\n')")
# Stil-Aufträge für den Lektor (reiner Code, kein zusätzlicher KI-Aufruf): dieselben Muster wie im Prüfcode (checks.js, KI_STIL)
_chk = (HERE / "checks.js").read_text(encoding="utf-8")
KI_STIL_SRC = "\n".join(z for z in _chk[_chk.index("const KI_STIL = ["):_chk.index("const kiStil = ")].split("\n") if not z.strip().startswith("//"))
STIL_LISTE = ("(() => { " + KI_STIL_SRC + "\n const mer = " + MERGED + "; const out = [];"
              " (mer.abschnitte || []).forEach(a => { const zitate = (a.aussagen || []).map(x => x.zitat || '').join(' ');"
              " String(a.text || '').split(/(?<=[.!?])\\s+|\\n+/).forEach(s => { const t = KI_STIL.find(([re]) => re.test(s) && !re.test(zitate));"
              " if (t && s.trim().length > 20) out.push({ abschnitt: a.id, satz: s.trim(), problem: t[1] }); }); });"
              " return out; })()")
j = lambda x: json.dumps(x, ensure_ascii=False)


def jl(x):
    """JSON als JS-Literal: n8n beendet Ausdrücke bei '}}' -> Klammern trennen."""
    t = j(x)
    while "}}" in t or "{{" in t:
        t = t.replace("}}", "} }").replace("{{", "{ {")
    return t


PROMPTS = {}


def expr(rolle, system, user_js, schema_name, sch):
    c = cfg[rolle]
    PROMPTS[rolle] = system
    return ("={{ JSON.stringify({ model: " + j(c["model"]) + ", reasoning_effort: " + j(c["reasoning_effort"]) +
            ", messages: [ { role: 'system', content: $('ZIM Knowledge Base').first().json.prompts." + rolle + " }, { role: 'user', content: " + user_js + " } ], response_format: " + jl(rf(schema_name, sch)) + " }) }}")


def expr_web(rolle, system, user_js, schema_name, sch):
    c = cfg[rolle]
    PROMPTS[rolle] = system
    return ("={{ JSON.stringify({ model: " + j(c["model"]) + ", reasoning: { effort: " + j(c["reasoning_effort"]) + " }"
            + ", tools: [ { type: 'web_search' } ]"
            + ", instructions: $('ZIM Knowledge Base').first().json.prompts." + rolle
            + ", input: " + user_js + ", text: { format: " + jl({"type": "json_schema", "name": schema_name, "strict": True, "schema": sch}) + " } }) }}")


EXPR = {
    "KI 1 · Analyst": expr("analyst", prompt("1_analyst.md"), PROJEKT_A, "analyse", SA),
    "KI 1a · Websuche": expr_web("websuche", prompt("1a_websuche.md"),
                                 "'SUCHANFRAGEN DES ANALYSTEN:\\n' + JSON.stringify(JSON.parse(" + INHALT("KI 1 · Analyst") + ").suchanfragen)"
                                 + " + '\\n\\nPROJEKT (nur zur Einordnung, Inhalte nicht in die Suche geben):\\n' + JSON.stringify(JSON.parse(" + INHALT("KI 1 · Analyst") + ").steckbrief.map(x => x.art + ': ' + x.inhalt))", "websuche", SWEB),
    "KI 1b · Strategy": expr("strategy", prompt("1c_strategy.md"),
                             PROJEKT + " + '\\n\\n=====\\nANALYSE:\\n' + " + INHALT("KI 1 · Analyst"), "strategy", SSTR),
    "KI 2a · Fachexperte": expr("fachexperte", prompt("2a_fachexperte.md"),
                                PROJEKT + " + '\\n\\n=====\\nANALYSE (inkl. Projekt-Steckbrief):\\n' + " + INHALT("KI 1 · Analyst")
                                + " + '\\n\\n=====\\nSTRATEGY (Gate A, zur Freigabe):\\n' + " + INHALT("KI 1b · Strategy"), "fachentwurf", SFX),
    "KI 2b · Marktanalyst": expr("markt", prompt("2b_marktanalyst.md"),
                                 PROJEKT + " + '\\n\\n=====\\nANALYSE (inkl. Projekt-Steckbrief):\\n' + " + INHALT("KI 1 · Analyst")
                                 + " + '\\n\\n=====\\nSTRATEGY:\\n' + " + INHALT("KI 1b · Strategy")
                                 + " + '\\n\\n=====\\nTECHNIKTEIL (Fachexperte, zur Abstimmung):\\n' + JSON.stringify(JSON.parse(" + INHALT("KI 2a · Fachexperte") + ").abschnitte.map(a => ({ id: a.id, text: a.text })))", "marktentwurf", SMA),
    "KI 2c · Nachrecherche": expr_web("nachrecherche", prompt("2c_nachrecherche.md"), LUECKEN, "nachrecherche", SWEB),
    "KI 3 · Reviewer": expr("reviewer", prompt("3_reviewer.md"), PROJEKT_N +" + '\\n\\n=====" + "\\nPROJEKT-STECKBRIEF (Analyst, belegt):\\n' + JSON.stringify(JSON.parse(" + INHALT("KI 1 · Analyst") + ").steckbrief)"
                            + " + '\\n\\n=====\\nENTWURF (Teil A/C Fachexperte, Teil B Marktanalyst):\\n\\n' + " + ENTWURF_TXT
                            + " + '\\n\\n=====\\nSTRATEGY:\\n' + " + INHALT("KI 1b · Strategy"), "gutachten", SR),
    "KI 4 · Editor": expr("editor", prompt("4_editor.md"), PROJEKT_N +" + '\\n\\n=====\\nENTWURF (JSON):\\n' + JSON.stringify(" + MERGED + ")"
                          + " + '\\n\\n=====\\nRECHNUNGEN (Platzhalter beibehalten):\\n' + JSON.stringify((JSON.parse(" + INHALT("KI 2b · Marktanalyst") + ").rechnungen || []).concat(JSON.parse(" + INHALT("KI 2a · Fachexperte") + ").rechnungen || []))"
                          + " + '\\n\\n=====\\nNACHRECHERCHE (neu gefunden zu den Lücken, vom Code geprüft, steht in Dokument K):\\n' + JSON.stringify(($('Nachrecherche (Quellenprüfung)').first().json.nachrecherche_neu || []).map(k => ({ id: k.id, zu_luecke: k.zu_frage, institution: k.quelle, jahr: k.jahr, geprueftes_zitat: k.zitat_geprueft, auszuege: k.auszug || '' })))"
                          + " + '\\n\\n=====\\nGUTACHTEN (JSON):\\n' + " + INHALT("KI 3 · Reviewer")
                          + " + '\\n\\n=====\\nSTRATEGY:\\n' + " + INHALT("KI 1b · Strategy")
                          + " + (($('Unterlagen eingeben').first().json.berater_hinweis || '').trim() ? '\\n\\n=====\\nHINWEISE DES BERATERS (Arbeitsauftrag aus seinem Urteil zur letzten Fassung – umsetzen, aber keine neuen Fakten erfinden):\\n' + $('Unterlagen eingeben').first().json.berater_hinweis : '')"
                          + " + '\\n\\n=====\\nSTIL-AUFTRÄGE – PFLICHT, zum Schluss erledigen (vom Code gefunden; jeden dieser Sätze im Ergebnis umformulieren, Inhalt und Beleg bleiben gleich):\\n' + JSON.stringify(" + STIL_LISTE + ")", "ueberarbeitung", SE),
}
for nm, ex in EXPR.items():
    innen = ex[len("={{"):-len("}}")]
    assert "{{" not in innen and "}}" not in innen, nm + ": '{{' oder '}}' im Ausdruck"

# Word-Vorlage: document.xml + schlanke styles.xml
vz = zipfile.ZipFile(P / schema["vorlage"])
sty = vz.read("word/styles.xml").decode("utf-8")
blocks = {m.group(1): m.group(0) for m in re.finditer(r'<w:style [^>]*w:styleId="([^"]+)"[^>]*>.*?</w:style>', sty, re.S)}
keep = ["Normal", "Title", "Subtitle", "Heading1", "Heading2", "Heading3", "Heading1Char", "Heading2Char", "TitleChar", "SubtitleChar", "DefaultParagraphFont", "TableNormal"]
STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + re.search(r"<w:styles[^>]*>", sty).group(0)
          + re.search(r"<w:docDefaults>.*?</w:docDefaults>", sty, re.S).group(0) + "".join(blocks[k] for k in keep if k in blocks) + "</w:styles>")
# Typografie des Antrags: Arial 10,5 pt, 1,25-zeilig, Blocksatz mit Silbentrennung (Deutsch), klare Überschriften,
# Teil A/B/C je auf neuer Seite, Aufzählung "Liste", Fußzeile mit Seitenzahl
FARBE, FARBE2 = "0F5E59", "134E4A"
_rpr = lambda sz, farbe="1F2933", fett=False: (f'<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>{"<w:b/><w:bCs/>" if fett else ""}'
                                               f'<w:color w:val="{farbe}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/><w:lang w:val="de-DE"/></w:rPr>')
NEUE_STILE = {
    "Normal": '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
              '<w:pPr><w:spacing w:before="0" w:after="160" w:line="300" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr>' + _rpr(21) + '</w:style>',
    "Title": '<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
             '<w:pPr><w:spacing w:before="0" w:after="120" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr>' + _rpr(44, FARBE, True) + '</w:style>',
    "Subtitle": '<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
                '<w:pPr><w:spacing w:after="360"/><w:jc w:val="left"/></w:pPr>' + _rpr(26, "52606D") + '</w:style>',
    "Heading1": '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="9"/><w:qFormat/>'
                '<w:pPr><w:keepNext/><w:keepLines/><w:pageBreakBefore/><w:pBdr><w:bottom w:val="single" w:sz="8" w:space="6" w:color="' + FARBE + '"/></w:pBdr>'
                '<w:spacing w:before="0" w:after="280" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/><w:outlineLvl w:val="0"/></w:pPr>' + _rpr(32, FARBE, True) + '</w:style>',
    "Heading2": '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="9"/><w:qFormat/>'
                '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="360" w:after="120" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/></w:pPr>' + _rpr(25, FARBE2, True) + '</w:style>',
    "Heading3": '<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="9"/><w:qFormat/>'
                '<w:pPr><w:keepNext/><w:spacing w:before="240" w:after="80"/><w:jc w:val="left"/><w:outlineLvl w:val="2"/></w:pPr>' + _rpr(22, FARBE2, True) + '</w:style>',
    "Liste": '<w:style w:type="paragraph" w:customStyle="1" w:styleId="Liste"><w:name w:val="Aufzählung Antrag"/><w:basedOn w:val="Normal"/><w:qFormat/>'
             '<w:pPr><w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:after="80"/><w:ind w:left="397" w:hanging="283"/><w:jc w:val="left"/></w:pPr></w:style>',
    "Fusszeile": '<w:style w:type="paragraph" w:customStyle="1" w:styleId="Fusszeile"><w:name w:val="Fußzeile Antrag"/><w:basedOn w:val="Normal"/>'
                 '<w:pPr><w:spacing w:after="0"/><w:jc w:val="right"/></w:pPr>' + _rpr(16, "6B7280") + '</w:style>',
}
for sid, xml in NEUE_STILE.items():
    alt = re.search(r'<w:style [^>]*w:styleId="%s"[^>]*>.*?</w:style>' % sid, STYLES, re.S)
    STYLES = STYLES.replace(alt.group(0), xml) if alt else STYLES.replace("</w:styles>", xml + "</w:styles>")
STYLES = re.sub(r'<w:lang w:val="en-US"', '<w:lang w:val="de-DE"', STYLES)
KB = {"gliederung": schema, "docx": {"document": vz.read("word/document.xml").decode("utf-8"), "styles": STYLES},
      "quellen": json.loads((P / "sources.json").read_text(encoding="utf-8"))["quellen"],
      "vertrauenswuerdige_quellen": VERTRAUEN,
      "foerderregeln": json.loads((P / "zim_foerderregeln.json").read_text(encoding="utf-8"))}
CODE = rd("checks.js").replace("__KB__", "$('ZIM Knowledge Base').first().json.code_basis").replace("__PLANUNG__", rd("planung/planung.js"))
KB_NODE = {
    "hinweis": "PROGRAM KNOWLEDGE – zentrale ZIM-Wissensbasis (öffentliche Quellen). Agenten + Belegprüfung. Kundendaten gehören NICHT hierher. Recherchekatalog: research_sources.md. Datenschutz: privacy_trust.md.",
    "quellen": KB["quellen"],
    "zim_rules": RULES,
    "zim_application_schema": schema,
    "zim_reviewer_criteria": CRITERIA,
    "evidence_policy": POLICY,
    "research_sources": RESEARCH,
    "privacy_trust": (P / "privacy_trust.md").read_text(encoding="utf-8"),
    "expert_backed": (P / "expert_backed.md").read_text(encoding="utf-8"),
    "prompts": PROMPTS,
    "code_basis": KB,
}
KB_CODE = ("// ZIM Knowledge Base (Program Knowledge) – generiert aus n8n/knowledge/program/ durch build_workflow.py.\n"
           "// Felder: quellen, zim_rules, zim_application_schema, zim_reviewer_criteria, evidence_policy, prompts (je Agent), code_basis (Vorlage/Schema für die Belegprüfung).\n"
           "return [{ json: " + j(KB_NODE) + " }];")

FELDER = [("projektakte", "Projektakte vom letzten Treffen (Datei .json) – leer lassen beim ersten Treffen", "file", False),
          ("treffen_datum", "Datum dieses Treffens", "date", False),
          ("abgabefrist", "Abgabefrist / Zieltermin für die Einreichung", "date", False),
          ("firma", "Firma (beim ersten Treffen)", "text", False), ("standort", "Standort", "text", False),
          ("beschaeftigte", "Beschäftigte (inkl. verbundener Unternehmen)", "number", False),
          ("geplante_kosten_eur", "Geplante Projektkosten (EUR) – optional, oft erst aus PM × Gehälter", "number", False),
          ("durchschnitt_personalkosten_eur_pro_pm", "Ø Personalkosten je PM (EUR, optional, für Kostenschätzung)", "number", False),
          ("antragsdatum", "Geplantes Antragsdatum", "date", False), ("projektstart", "Geplanter Projektstart", "date", False),
          ("laufzeit_monate", "Laufzeit (Monate)", "number", False),
          ("notizen", "Gesprächsnotizen DIESES Treffens (frei)", "textarea", False),
          ("unterlagen", "Neue Unterlagen des Kunden (Text, optional, nur freigegebene)", "textarea", False),
          ("quellen_freigeben", "Literatur-Kandidaten freigeben (Gate B), z. B. K1, K4", "text", False)]
nid = lambda n: str(uuid.uuid5(uuid.NAMESPACE_URL, "glasbox-v4-" + n))
http = lambda name, pos: {"id": nid(name), "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": pos,
    "parameters": {"method": "POST", "url": "https://api.openai.com/v1/chat/completions", "authentication": "predefinedCredentialType",
                   "nodeCredentialType": "openAiApi", "sendBody": True, "specifyBody": "json", "jsonBody": EXPR[name], "options": {"timeout": 240000}},
    "credentials": {"openAiApi": {"id": "", "name": "OpenAI account"}}}
http_web = lambda name, pos: {**http(name, pos), "parameters": {**http(name, pos)["parameters"], "url": "https://api.openai.com/v1/responses"}}
nodes = [
    {"id": nid("form"), "name": "Unterlagen eingeben", "type": "n8n-nodes-base.formTrigger", "typeVersion": 2.5, "position": [0, 0], "webhookId": nid("form-wh"),
     "parameters": {"formTitle": "ZIM-Antrags-Co-Pilot – Treffen erfassen", "formDescription": "Ein Lauf pro Treffen mit dem Kunden. Erstes Treffen: Stammdaten + Notizen. Folgetreffen: Projektakte vom letzten Lauf hochladen + neues Material. Nur fiktive/öffentliche/freigegebene Daten.",
                    "formFields": {"values": [{"fieldName": n, "fieldLabel": l, "fieldType": t, "requiredField": r, **({"multipleFiles": False, "acceptFileTypes": ".json"} if t == "file" else {})} for n, l, t, r in FELDER] + [
                        {"fieldName": "antworten_runde2", "fieldLabel": "Antworten des Kunden seit dem letzten Treffen (optional, z. B. F1: … / F2: …)", "fieldType": "textarea", "requiredField": False},
                        {"fieldName": "planung_json", "fieldLabel": "Projektplanung (optional, JSON: Arbeitspakete, Personal, Kosten – siehe n8n/planung/PLANUNG.md)", "fieldType": "textarea", "requiredField": False},
                        {"fieldName": "gate_b_freigabe", "fieldLabel": "Neu freigegebene Quellen für das Quellenregister (Gate B, optional)", "fieldType": "textarea", "requiredField": False},
                        {"fieldName": "vorhandene_unterlagen", "fieldLabel": "Welche Unterlagen liegen schon vor?", "fieldType": "checkbox",
                         "fieldOptions": {"values": [{"option": c["kurz"]} for c in schema["checkliste_a"]]}, "requiredField": False}]},
                    "responseMode": "lastNode", "options": {"buttonLabel": "Antragsentwurf erstellen", "path": "zim-copilot"}}},
    {"id": nid("akte"), "name": "Projektakte", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [110, 0],
     "parameters": {"mode": "runOnceForAllItems", "language": "javaScript", "jsCode": rd("projektakte.js")}},
    {"id": nid("kb"), "name": "ZIM Knowledge Base", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [220, 0],
     "parameters": {"mode": "runOnceForAllItems", "language": "javaScript", "jsCode": KB_CODE}},
    http("KI 1 · Analyst", [400, 0]), http_web("KI 1a · Websuche", [455, 0]),
    {"id": nid("recherche"), "name": "Recherche (Quellenprüfung)", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [510, 0],
     "parameters": {"mode": "runOnceForAllItems", "language": "javaScript", "jsCode": rd("recherche.js")}},
    http("KI 1b · Strategy", [620, 0]), http("KI 2a · Fachexperte", [840, 0]),
    http("KI 2b · Marktanalyst", [1060, 0]), http_web("KI 2c · Nachrecherche", [1120, 0]),
    {"id": nid("nachrecherche"), "name": "Nachrecherche (Quellenprüfung)", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [1170, 0],
     "parameters": {"mode": "runOnceForAllItems", "language": "javaScript", "jsCode": rd("recherche.js").replace("const WEB_KNOTEN = 'KI 1a · Websuche';", "const WEB_KNOTEN = 'KI 2c · Nachrecherche';").replace("const BASIS_KNOTEN = '';", "const BASIS_KNOTEN = 'Recherche (Quellenprüfung)';")}},
    http("KI 3 · Reviewer", [1280, 0]), http("KI 4 · Editor", [1500, 0]),
    {"id": nid("code"), "name": "Belegprüfung + Antrag", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [1720, 0],
     "parameters": {"mode": "runOnceForAllItems", "language": "javaScript", "jsCode": CODE}},
    {"id": nid("end"), "name": "Ergebnis anzeigen", "type": "n8n-nodes-base.form", "typeVersion": 2.5, "position": [1940, 0], "webhookId": nid("end-wh"),
     "parameters": {"operation": "completion", "respondWith": "showText", "responseText": "={{ $json.html }}"}},
]
order = [n["name"] for n in nodes]
pos = {"Unterlagen eingeben": [-200, 220], "Projektakte": [0, 220], "ZIM Knowledge Base": [840, -140],
       "KI 1 · Analyst": [400, 220], "KI 1a · Websuche": [460, 360], "Recherche (Quellenprüfung)": [560, 360], "KI 1b · Strategy": [620, 220], "KI 2a · Fachexperte": [840, 220],
       "KI 2b · Marktanalyst": [1060, 220], "KI 2c · Nachrecherche": [1120, 360], "Nachrecherche (Quellenprüfung)": [1220, 360], "KI 3 · Reviewer": [1280, 220], "KI 4 · Editor": [1500, 220],
       "Belegprüfung + Antrag": [1720, 220], "Ergebnis anzeigen": [1940, 220]}
for n in nodes:
    n["position"] = pos[n["name"]]
sticky = lambda name, text, x, y, w, h, color: {"id": nid(name), "name": name, "type": "n8n-nodes-base.stickyNote", "typeVersion": 1, "position": [x, y],
                                                "parameters": {"content": text, "width": w, "height": h, "color": color}}
nodes += [
    sticky("Notiz Knowledge Base", "## ZIM Knowledge Base (MVP)\nRegeln, Schema, Research-Katalog, Expert-Gates A–D.\nAlle Agenten: `$('ZIM Knowledge Base')`.", 720, -360, 400, 280, 4),
    sticky("Notiz Agenten", "## MVP Pipeline (n8n)\nAnalyst → Strategy (A) → Fachexperte (Teil A+C) → Marktanalyst (Teil B) → Reviewer → Editor\nQualität: N2 + R1 (Gate-B-Freigabe) einspielen", 380, 40, 1200, 280, 5),
    sticky("Notiz Ergebnis", "## Beraterblatt Gates A–D\nA Strategy · B Research → R1 · C Fragen → N2 · D Freigabe\nAntrag = Klasse 1 inkl. R1", 1660, 40, 380, 280, 6),
    sticky("Notiz Kundendaten", "## Project Knowledge\nM + N1 + N2 + R1 + U1\nprivacy_trust.md", -80, 40, 260, 280, 7),
]
wf = {"name": "Glasbox MVP v1 – ZIM-Co-Pilot (expert-backed, Gates A–D)", "nodes": nodes,
      "connections": {a: {"main": [[{"node": b, "type": "main", "index": 0}]]} for a, b in zip(order, order[1:])},
      "settings": {"executionOrder": "v1"}, "pinData": {}}
(HERE / "workflow.json").write_text(json.dumps(wf, ensure_ascii=False, indent=1), encoding="utf-8")
print("workflow.json:", len(nodes), "Knoten,", round((HERE / "workflow.json").stat().st_size / 1024), "KB · Ausdrücke n8n-tauglich")
