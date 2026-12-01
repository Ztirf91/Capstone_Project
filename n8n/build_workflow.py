"""Baut Glasbox MVP v1: ZIM-Co-Pilot expert-backed (Blege/Grantific-inspiriert).

  Formular (M,N1,U1[,N2]) -> KB -> Analyst -> Research -> Strategy -> Writer -> Reviewer -> Editor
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
RULES = (P / "zim_rules.md").read_text(encoding="utf-8")
CRITERIA = (P / "zim_reviewer_criteria.md").read_text(encoding="utf-8")
POLICY = (P / "evidence_policy.md").read_text(encoding="utf-8")
RESEARCH = (P / "research_sources.md").read_text(encoding="utf-8")
ids = [a["id"] for a in schema["abschnitte"]]
SCHEMA_TXT = "\n".join(f'{a["id"]} {a["titel"]} – Leitfragen: {" | ".join(a["leitfragen"])} – Argumentation: {"; ".join(a["argumentation"])}' for a in schema["abschnitte"])


def prompt(name):
    return (rd("prompts/" + name).replace("{{RULES}}", RULES).replace("{{SCHEMA}}", SCHEMA_TXT)
            .replace("{{CRITERIA}}", CRITERIA).replace("{{POLICY}}", POLICY).replace("{{RESEARCH}}", RESEARCH))


O = lambda props: {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}
s = {"type": "string"}
E = lambda *v: {"type": "string", "enum": list(v)}
DOK = E("M", "N1", "N2", "R1", "U1")
FRAGE = O({"frage": s, "adressat": E("Kunde: Entwicklung/Technik", "Kunde: Geschäftsführung", "Recherche", "Entscheidung Berater"),
           "prioritaet": {"type": "integer", "enum": [1, 2, 3]}, "warum": s, "abschnitte": {"type": "array", "items": E(*ids)}})
ENTWURF = {
    "kopf": O({"vorhabentitel": s, "akronym": s}),
    "abschnitte": {"type": "array", "items": O({
        "id": E(*ids), "text": s,
        "aussagen": {"type": "array", "items": O({"satz": s, "quelle_dok": DOK, "zitat": s,
                                                 "art": E("Stammdaten", "Kundenangabe", "eigene Vorarbeit", "Einschätzung des Kunden", "Rechnung")})},
        "vorschlaege": {"type": "array", "items": O({"text": s})}})},
    "kalkulation": O({
        "personal": {"type": "array", "items": O({"rolle": s, "personenmonate": {"type": ["number", "null"]}, "quelle_dok": DOK, "zitat": s})},
        "auftraege": {"type": "array", "items": O({"auftragnehmer": s, "betrag_eur": {"type": ["number", "null"]}, "quelle_dok": DOK, "zitat": s})}}),
}
SA = O({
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
        "kategorie": E("Beleg trägt Aussage nicht", "unbelegter Schluss", "schwaches Innovationsargument", "technisches Risiko unzureichend", "Widerspruch", "Warnsignal Förderfähigkeit", "fehlende Information"),
        "einwand": s, "verbesserung": s, "fundstelle": s})},
    "fragen": {"type": "array", "items": FRAGE},
    "menschliches_urteil": {"type": "array", "items": s}})
SE = O({**ENTWURF, "aenderungen": {"type": "array", "items": O({"abschnitt_id": E(*ids), "was": s})}})
rf = lambda name, sch: {"type": "json_schema", "json_schema": {"name": name, "strict": True, "schema": sch}}

# Projektwissen -> Dokumente M / N1 / N2 (Runde 2) / R1 (Gate-B-Freigabe) / U1
DOKUMENTE = ("(f => { const keys = ['firma','standort','beschaeftigte','geplante_kosten_eur','antragsdatum','projektstart','laufzeit_monate'];"
             " const M = keys.filter(k => f[k] !== undefined && f[k] !== null && String(f[k]).trim() !== '').map(k => k + ': ' + f[k]).join('\\n');"
             " const d = [{ id: 'M', titel: 'Stammdaten', text: M }, { id: 'N1', titel: 'Gesprächsnotizen', text: String(f.notizen || '') }];"
             " const n2 = String(f.antworten_runde2 || '').trim();"
             " if (n2) d.push({ id: 'N2', titel: 'Kundenantworten Runde 2 (Gate C Rücklauf)', text: n2 });"
             " const r1 = String(f.gate_b_freigabe || '').trim();"
             " if (r1) d.push({ id: 'R1', titel: 'Freigegebene Recherche Gate B (Stand der Technik / Markt)', text: r1 });"
             " if (String(f.unterlagen || '').trim()) d.push({ id: 'U1', titel: 'Unterlagen', text: String(f.unterlagen) }); return d; })")
FORM = "$('Unterlagen eingeben').first().json"
PROJEKT = "'PROJECT KNOWLEDGE (einzige Quelle für Projektfakten):\\n\\n' + (" + DOKUMENTE + "(" + FORM + ")).map(d => '### Dokument ' + d.id + ' – ' + d.titel + '\\n' + d.text).join('\\n\\n')"
INHALT = lambda node: "$('" + node + "').first().json.choices[0].message.content"
ENTWURF_TXT = ("JSON.parse(" + INHALT("KI 2 · Writer") + ").abschnitte.map(a => '## ' + a.id + '\\nENTWURFSTEXT: ' + a.text + '\\nBELEGE:\\n' + "
               "a.aussagen.map(x => '- ' + x.satz + ' | Art: ' + x.art + ' | Quelle ' + x.quelle_dok + ', Zitat: ' + x.zitat).join('\\n')).join('\\n\\n')")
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


EXPR = {
    "KI 1 · Analyst": expr("analyst", prompt("1_analyst.md"), PROJEKT, "analyse", SA),
    "KI 1b · Research": expr("research", prompt("1b_research.md"),
                             PROJEKT + " + '\\n\\n=====\\nANALYSE (Agent 1):\\n' + " + INHALT("KI 1 · Analyst"), "research", SRES),
    "KI 1c · Strategy": expr("strategy", prompt("1c_strategy.md"),
                             PROJEKT + " + '\\n\\n=====\\nANALYSE:\\n' + " + INHALT("KI 1 · Analyst")
                             + " + '\\n\\n=====\\nRESEARCH (ungeprüft, Gate B):\\n' + " + INHALT("KI 1b · Research"), "strategy", SSTR),
    "KI 2 · Writer": expr("writer", prompt("2_writer.md"),
                          PROJEKT + " + '\\n\\n=====\\nANALYSE:\\n' + " + INHALT("KI 1 · Analyst")
                          + " + '\\n\\n=====\\nRESEARCH (Gate B, ungeprüft):\\n' + " + INHALT("KI 1b · Research")
                          + " + '\\n\\n=====\\nSTRATEGY (Gate A, zur Freigabe):\\n' + " + INHALT("KI 1c · Strategy"), "entwurf", SW),
    "KI 3 · Reviewer": expr("reviewer", prompt("3_reviewer.md"), PROJEKT + " + '\\n\\n=====\\nENTWURF DES WRITERS:\\n\\n' + " + ENTWURF_TXT
                            + " + '\\n\\n=====\\nSTRATEGY:\\n' + " + INHALT("KI 1c · Strategy"), "gutachten", SR),
    "KI 4 · Editor": expr("editor", prompt("4_editor.md"), PROJEKT + " + '\\n\\n=====\\nENTWURF (JSON):\\n' + " + INHALT("KI 2 · Writer")
                          + " + '\\n\\n=====\\nGUTACHTEN (JSON):\\n' + " + INHALT("KI 3 · Reviewer")
                          + " + '\\n\\n=====\\nSTRATEGY:\\n' + " + INHALT("KI 1c · Strategy"), "ueberarbeitung", SE),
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
KB = {"gliederung": schema, "docx": {"document": vz.read("word/document.xml").decode("utf-8"), "styles": STYLES},
      "quellen": json.loads((P / "sources.json").read_text(encoding="utf-8"))["quellen"],
      "foerderregeln": json.loads((P / "zim_foerderregeln.json").read_text(encoding="utf-8"))}
CODE = rd("checks.js").replace("__KB__", "$('ZIM Knowledge Base').first().json.code_basis").replace("__DOKUMENTE__", DOKUMENTE).replace("__PLANUNG__", rd("planung/planung.js"))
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

FELDER = [("firma", "Firma", "text", True), ("standort", "Standort", "text", False),
          ("beschaeftigte", "Beschäftigte (inkl. verbundener Unternehmen)", "number", True),
          ("geplante_kosten_eur", "Geplante Projektkosten (EUR) – optional, oft erst aus PM × Gehälter", "number", False),
          ("durchschnitt_personalkosten_eur_pro_pm", "Ø Personalkosten je PM (EUR, optional, für Kostenschätzung)", "number", False),
          ("antragsdatum", "Geplantes Antragsdatum", "date", True), ("projektstart", "Geplanter Projektstart", "date", True),
          ("laufzeit_monate", "Laufzeit (Monate)", "number", False),
          ("notizen", "Gesprächsnotizen (frei, so wie nach dem Erstgespräch)", "textarea", True),
          ("unterlagen", "Unterlagen, z. B. Projektskizze (optional, nur freigegebene)", "textarea", False)]
nid = lambda n: str(uuid.uuid5(uuid.NAMESPACE_URL, "glasbox-v4-" + n))
http = lambda name, pos: {"id": nid(name), "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": pos,
    "parameters": {"method": "POST", "url": "https://api.openai.com/v1/chat/completions", "authentication": "predefinedCredentialType",
                   "nodeCredentialType": "openAiApi", "sendBody": True, "specifyBody": "json", "jsonBody": EXPR[name], "options": {"timeout": 600000}},
    "credentials": {"openAiApi": {"id": "", "name": "OpenAI account"}}}
nodes = [
    {"id": nid("form"), "name": "Unterlagen eingeben", "type": "n8n-nodes-base.formTrigger", "typeVersion": 2.5, "position": [0, 0], "webhookId": nid("form-wh"),
     "parameters": {"formTitle": "ZIM-Antrags-Co-Pilot (MVP v1)", "formDescription": "Runde 1: Notizen. Runde 2: antworten_runde2 (N2) + optional gate_b_freigabe (R1). Nur fiktive/öffentliche/freigegebene Daten. Gates A–D auf dem Blatt.",
                    "formFields": {"values": [{"fieldName": n, "fieldLabel": l, "fieldType": t, "requiredField": r} for n, l, t, r in FELDER] + [
                        {"fieldName": "antworten_runde2", "fieldLabel": "Runde 2 – Kundenantworten (optional, z. B. F1: … / F2: …)", "fieldType": "textarea", "requiredField": False},
                        {"fieldName": "planung_json", "fieldLabel": "Projektplanung (optional, JSON: Arbeitspakete, Personal, Kosten – siehe n8n/planung/PLANUNG.md)", "fieldType": "textarea", "requiredField": False},
                        {"fieldName": "gate_b_freigabe", "fieldLabel": "Gate B – freigegebene SdT-/Markt-Zeilen (optional → Dokument R1)", "fieldType": "textarea", "requiredField": False},
                        {"fieldName": "vorhandene_unterlagen", "fieldLabel": "Welche Unterlagen liegen schon vor?", "fieldType": "checkbox",
                         "fieldOptions": {"values": [{"option": c["kurz"]} for c in schema["checkliste_a"]]}, "requiredField": False}]},
                    "responseMode": "lastNode", "options": {"buttonLabel": "Antragsentwurf erstellen", "path": "zim-copilot"}}},
    {"id": nid("kb"), "name": "ZIM Knowledge Base", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [220, 0],
     "parameters": {"mode": "runOnceForAllItems", "language": "javaScript", "jsCode": KB_CODE}},
    http("KI 1 · Analyst", [400, 0]), http("KI 1b · Research", [620, 0]), http("KI 1c · Strategy", [840, 0]),
    http("KI 2 · Writer", [1060, 0]), http("KI 3 · Reviewer", [1280, 0]), http("KI 4 · Editor", [1500, 0]),
    {"id": nid("code"), "name": "Belegprüfung + Antrag", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [1720, 0],
     "parameters": {"mode": "runOnceForAllItems", "language": "javaScript", "jsCode": CODE}},
    {"id": nid("end"), "name": "Ergebnis anzeigen", "type": "n8n-nodes-base.form", "typeVersion": 2.5, "position": [1940, 0], "webhookId": nid("end-wh"),
     "parameters": {"operation": "completion", "respondWith": "showText", "responseText": "={{ $json.html }}"}},
]
order = [n["name"] for n in nodes]
pos = {"Unterlagen eingeben": [0, 220], "ZIM Knowledge Base": [840, -140],
       "KI 1 · Analyst": [400, 220], "KI 1b · Research": [620, 220], "KI 1c · Strategy": [840, 220],
       "KI 2 · Writer": [1060, 220], "KI 3 · Reviewer": [1280, 220], "KI 4 · Editor": [1500, 220],
       "Belegprüfung + Antrag": [1720, 220], "Ergebnis anzeigen": [1940, 220]}
for n in nodes:
    n["position"] = pos[n["name"]]
sticky = lambda name, text, x, y, w, h, color: {"id": nid(name), "name": name, "type": "n8n-nodes-base.stickyNote", "typeVersion": 1, "position": [x, y],
                                                "parameters": {"content": text, "width": w, "height": h, "color": color}}
nodes += [
    sticky("Notiz Knowledge Base", "## ZIM Knowledge Base (MVP)\nRegeln, Schema, Research-Katalog, Expert-Gates A–D.\nAlle Agenten: `$('ZIM Knowledge Base')`.", 720, -360, 400, 280, 4),
    sticky("Notiz Agenten", "## MVP Pipeline (n8n)\nAnalyst → Research (B) → Strategy (A) → Writer → Reviewer → Editor\nQualität: N2 + R1 (Gate-B-Freigabe) einspielen", 380, 40, 1200, 280, 5),
    sticky("Notiz Ergebnis", "## Beraterblatt Gates A–D\nA Strategy · B Research → R1 · C Fragen → N2 · D Freigabe\nAntrag = Klasse 1 inkl. R1", 1660, 40, 380, 280, 6),
    sticky("Notiz Kundendaten", "## Project Knowledge\nM + N1 + N2 + R1 + U1\nprivacy_trust.md", -80, 40, 260, 280, 7),
]
wf = {"name": "Glasbox MVP v1 – ZIM-Co-Pilot (expert-backed, Gates A–D)", "nodes": nodes,
      "connections": {a: {"main": [[{"node": b, "type": "main", "index": 0}]]} for a, b in zip(order, order[1:])},
      "settings": {"executionOrder": "v1"}, "pinData": {}}
(HERE / "workflow.json").write_text(json.dumps(wf, ensure_ascii=False, indent=1), encoding="utf-8")
print("workflow.json:", len(nodes), "Knoten,", round((HERE / "workflow.json").stat().st_size / 1024), "KB · Ausdrücke n8n-tauglich")
