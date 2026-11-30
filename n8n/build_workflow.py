"""Baut den n8n-PoC v4: ZIM-Co-Pilot mit zentraler Knowledge Base und vier KI-Rollen.

  Formular -> KI 1 Analyst (Gap-Analyse) -> KI 2 Writer -> KI 3 Reviewer -> KI 4 Editor
           -> Code: Belegprüfung + Word-Antrag + Ansicht -> Ergebnisseite

Program Knowledge: knowledge/program/ (zim_rules.md, zim_application_schema.json, zim_reviewer_criteria.md,
evidence_policy.md, sources.json, vorlage/*.docx) – wird direkt in die Prompts eingebettet (kein Vektorspeicher).
Project Knowledge: nur aus dem Formular (Stammdaten M, Notizen N1, Unterlagen U1).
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
ids = [a["id"] for a in schema["abschnitte"]]
SCHEMA_TXT = "\n".join(f'{a["id"]} {a["titel"]} – Leitfragen: {" | ".join(a["leitfragen"])} – Argumentation: {"; ".join(a["argumentation"])}' for a in schema["abschnitte"])


def prompt(name):
    return (rd("prompts/" + name).replace("{{RULES}}", RULES).replace("{{SCHEMA}}", SCHEMA_TXT)
            .replace("{{CRITERIA}}", CRITERIA).replace("{{POLICY}}", POLICY))


O = lambda props: {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}
s = {"type": "string"}
E = lambda *v: {"type": "string", "enum": list(v)}
DOK = E("M", "N1", "U1")
FRAGE = O({"frage": s, "adressat": E("Kunde: Entwicklung/Technik", "Kunde: Geschäftsführung", "Recherche", "Entscheidung Berater"),
           "prioritaet": {"type": "integer", "enum": [1, 2, 3]}, "warum": s, "abschnitte": {"type": "array", "items": E(*ids)}})
ENTWURF = {
    "kopf": O({"vorhabentitel": s, "akronym": s}),
    "abschnitte": {"type": "array", "items": O({
        "id": E(*ids), "text": s,
        "aussagen": {"type": "array", "items": O({"satz": s, "quelle_dok": E("M", "N1", "U1", "Fachwissen"), "zitat": s,
                                                 "art": E("Stammdaten", "Kundenangabe", "eigene Vorarbeit", "Einschätzung des Kunden", "fachliche Herleitung")})},
        "vorschlaege": {"type": "array", "items": O({"text": s})}})},
    "kalkulation": O({
        "personal": {"type": "array", "items": O({"rolle": s, "personenmonate": {"type": ["number", "null"]}, "quelle_dok": DOK, "zitat": s})},
        "auftraege": {"type": "array", "items": O({"auftragnehmer": s, "betrag_eur": {"type": ["number", "null"]}, "quelle_dok": DOK, "zitat": s})}}),
}
SA = O({
    "foerderfaehigkeit": O({"einschaetzung": E("voraussichtlich förderfähig", "unklar", "kritisch"), "begruendung": s,
                            "kriterien": {"type": "array", "items": O({"kriterium": s, "status": E("erfüllt", "unklar", "nicht erfüllt"), "begruendung": s, "fundstelle": s})}}),
    "fakten": {"type": "array", "items": O({"abschnitt_id": E(*ids), "aussage": s, "quelle_dok": DOK, "zitat": s})},
    "luecken": {"type": "array", "items": O({"abschnitt_id": E(*ids), "was_fehlt": s})},
    "widersprueche": {"type": "array", "items": s},
    "fragen": {"type": "array", "items": FRAGE}})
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

# Projektwissen -> Dokumente M / N1 / U1 (eine Definition für alle Knoten)
DOKUMENTE = ("(f => { const keys = ['firma','standort','beschaeftigte','geplante_kosten_eur','antragsdatum','projektstart','laufzeit_monate'];"
             " const M = keys.filter(k => f[k] !== undefined && f[k] !== null && String(f[k]).trim() !== '').map(k => k + ': ' + f[k]).join('\\n');"
             " const d = [{ id: 'M', titel: 'Stammdaten', text: M }, { id: 'N1', titel: 'Gesprächsnotizen', text: String(f.notizen || '') }];"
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
    "KI 2 · Writer": expr("writer", prompt("2_writer.md"), PROJEKT + " + '\\n\\n=====\\nANALYSE (Agent 1):\\n' + " + INHALT("KI 1 · Analyst"), "entwurf", SW),
    "KI 3 · Reviewer": expr("reviewer", prompt("3_reviewer.md"), PROJEKT + " + '\\n\\n=====\\nENTWURF DES WRITERS:\\n\\n' + " + ENTWURF_TXT, "gutachten", SR),
    "KI 4 · Editor": expr("editor", prompt("4_editor.md"), PROJEKT + " + '\\n\\n=====\\nENTWURF (JSON):\\n' + " + INHALT("KI 2 · Writer") + " + '\\n\\n=====\\nGUTACHTEN (JSON):\\n' + " + INHALT("KI 3 · Reviewer"), "ueberarbeitung", SE),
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
      "quellen": json.loads((P / "sources.json").read_text(encoding="utf-8"))["quellen"]}
CODE = rd("checks.js").replace("__KB__", "$('ZIM Knowledge Base').first().json.code_basis").replace("__DOKUMENTE__", DOKUMENTE)
KB_NODE = {
    "hinweis": "PROGRAM KNOWLEDGE – zentrale ZIM-Wissensbasis (öffentliche Quellen). Wird von allen vier Agenten und der Belegprüfung gelesen. Quelle: n8n/knowledge/program/ (versioniert im Repo). Kundendaten gehören NICHT hierher.",
    "quellen": KB["quellen"],
    "zim_rules": RULES,
    "zim_application_schema": schema,
    "zim_reviewer_criteria": CRITERIA,
    "evidence_policy": POLICY,
    "prompts": PROMPTS,
    "code_basis": KB,
}
KB_CODE = ("// ZIM Knowledge Base (Program Knowledge) – generiert aus n8n/knowledge/program/ durch build_workflow.py.\n"
           "// Felder: quellen, zim_rules, zim_application_schema, zim_reviewer_criteria, evidence_policy, prompts (je Agent), code_basis (Vorlage/Schema für die Belegprüfung).\n"
           "return [{ json: " + j(KB_NODE) + " }];")

FELDER = [("firma", "Firma", "text", True), ("standort", "Standort", "text", False),
          ("beschaeftigte", "Beschäftigte (inkl. verbundener Unternehmen)", "number", True),
          ("geplante_kosten_eur", "Geplante Projektkosten (EUR)", "number", True),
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
     "parameters": {"formTitle": "ZIM-Antrags-Co-Pilot (PoC)", "formDescription": "Unterlagen nach dem Erstgespräch eingeben. NUR fiktive, öffentliche oder freigegebene Daten.",
                    "formFields": {"values": [{"fieldName": n, "fieldLabel": l, "fieldType": t, "requiredField": r} for n, l, t, r in FELDER] + [
                        {"fieldName": "vorhandene_unterlagen", "fieldLabel": "Welche Unterlagen liegen schon vor?", "fieldType": "checkbox",
                         "fieldOptions": {"values": [{"option": c["kurz"]} for c in schema["checkliste_a"]]}, "requiredField": False}]},
                    "responseMode": "lastNode", "options": {"buttonLabel": "Antragsentwurf erstellen", "path": "zim-copilot"}}},
    {"id": nid("kb"), "name": "ZIM Knowledge Base", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [220, 0],
     "parameters": {"mode": "runOnceForAllItems", "language": "javaScript", "jsCode": KB_CODE}},
    http("KI 1 · Analyst", [440, 0]), http("KI 2 · Writer", [660, 0]), http("KI 3 · Reviewer", [880, 0]), http("KI 4 · Editor", [1100, 0]),
    {"id": nid("code"), "name": "Belegprüfung + Antrag", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [1320, 0],
     "parameters": {"mode": "runOnceForAllItems", "language": "javaScript", "jsCode": CODE}},
    {"id": nid("end"), "name": "Ergebnis anzeigen", "type": "n8n-nodes-base.form", "typeVersion": 2.5, "position": [1540, 0], "webhookId": nid("end-wh"),
     "parameters": {"operation": "completion", "respondWith": "showText", "responseText": "={{ $json.html }}"}},
]
order = [n["name"] for n in nodes]
# Layout wie Zielbild: Knowledge Base oberhalb der Agenten-Reihe; Notizen machen den Zugriff aller Agenten sichtbar
pos = {"Unterlagen eingeben": [0, 200], "ZIM Knowledge Base": [660, -120], "KI 1 · Analyst": [440, 200], "KI 2 · Writer": [660, 200],
       "KI 3 · Reviewer": [880, 200], "KI 4 · Editor": [1100, 200], "Belegprüfung + Antrag": [1320, 200], "Ergebnis anzeigen": [1540, 200]}
for n in nodes:
    n["position"] = pos[n["name"]]
sticky = lambda name, text, x, y, w, h, color: {"id": nid(name), "name": name, "type": "n8n-nodes-base.stickyNote", "typeVersion": 1, "position": [x, y],
                                                "parameters": {"content": text, "width": w, "height": h, "color": color}}
nodes += [
    sticky("Notiz Knowledge Base", "## Central ZIM Knowledge Base\nProgram Knowledge (öffentlich): Richtlinie 2025, Antragsschema, Prüfkriterien, Belegpolitik, Quellen.\n**Alle vier Agenten lesen hieraus** – per Verweis `$('ZIM Knowledge Base')` im JSON-Feld (n8n zeichnet Datenzugriffe nicht als Linie).", 560, -330, 420, 330, 4),
    sticky("Notiz Agenten", "## 4 KI-Agenten (je mit Zugriff auf die Knowledge Base)\n1 Analyst & Gap Analysis → 2 Writer → 3 Reviewer → 4 Editor", 400, 60, 820, 300, 5),
    sticky("Notiz Ergebnis", "## Deterministic Evidence Check → Antragsentwurf (Word) + Kundenfragen → Human Expert Review\nKeine KI im Code-Knoten. Der Berater gibt frei.", 1260, 60, 400, 300, 6),
    sticky("Notiz Kundendaten", "## Customer Information\nProject Knowledge: nur fiktive, öffentliche oder freigegebene Daten.", -60, 60, 260, 300, 7),
]
wf = {"name": "Glasbox PoC v4.1 – ZIM-Co-Pilot (Knowledge Base + 4 Agenten)", "nodes": nodes,
      "connections": {a: {"main": [[{"node": b, "type": "main", "index": 0}]]} for a, b in zip(order, order[1:])},
      "settings": {"executionOrder": "v1"}, "pinData": {}}
(HERE / "workflow.json").write_text(json.dumps(wf, ensure_ascii=False, indent=1), encoding="utf-8")
print("workflow.json:", len(nodes), "Knoten,", round((HERE / "workflow.json").stat().st_size / 1024), "KB · Ausdrücke n8n-tauglich")
