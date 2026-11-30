"""Baut aus den Quelldateien den n8n-Workflow und die beiden HTML-Ansichten.

Quellen (eine Wahrheit für n8n, Python-Runner und Demo):
  knowledge/foerderwissen/*.json   Förderwissen (Gliederung, Richtlinienauszüge, Quellenregister)
  prompts/1_…4_*.md                die vier KI-Rollen
  copilot_core.js                  Anfragen bauen + deterministische Prüfungen (keine KI)
  app/copilot_app.html             Hauptansicht (Antragsentwurf)
  model_config.json                Modell
Ausgaben:
  workflow.json                    n8n-Import (14 Knoten, 3 Webhooks)
  demo/copilot_demo.html           Offline-Demo mit aufgezeichnetem Lauf (benötigt demo/runde1.json, demo/runde2.json)

Aufruf:  python n8n/build_workflow.py
"""
import json
import uuid
from pathlib import Path

HERE = Path(__file__).parent
K = HERE / "knowledge"
rd = lambda p: (HERE / p).read_text(encoding="utf-8")
cfg = json.loads(rd("model_config.json"))
KB = {
    "gliederung": json.loads((K / "foerderwissen" / "gliederung_zim_ep.json").read_text(encoding="utf-8")),
    "regeln": json.loads((K / "foerderwissen" / "richtlinie_regeln.json").read_text(encoding="utf-8")),
    "quellen": json.loads((K / "foerderwissen" / "quellen.json").read_text(encoding="utf-8")),
    "prompts": {"redakteur": rd("prompts/1_redakteur.md"), "pruefer": rd("prompts/2_pruefer.md"),
                "rueckfragen": rd("prompts/3_rueckfragen.md"), "ueberarbeiter": rd("prompts/4_ueberarbeiter.md")},
    "model": cfg["model"], "reasoning": cfg["reasoning_effort"],
}
CORE = rd("copilot_core.js")
APP = rd("app/copilot_app.html")
DOSSIER = json.loads((K / "projektwissen" / "demo_dossier.json").read_text(encoding="utf-8"))


def mit_config(conf: dict) -> str:
    js = json.dumps(conf, ensure_ascii=False).replace("</", "<\\/")
    return APP.replace("<script>\n/* Daten:", f"<script>window.COPILOT_CONFIG = {js};</script>\n<script>\n/* Daten:", 1)


def code(body: str) -> str:
    return ("// Kern aus copilot_core.js (identisch mit dem Python-Runner) + Wissensbasis\n"
            "const KB = " + json.dumps(KB, ensure_ascii=False) + ";\n" + CORE + "\nconst cp = makeCopilot(KB);\n// ---- Schritt ----\n" + body)


def webhook(name, method, path, pos):
    return {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, name)), "name": name, "type": "n8n-nodes-base.webhook", "typeVersion": 2.1,
            "position": pos, "webhookId": str(uuid.uuid5(uuid.NAMESPACE_URL, "wh-" + path)),
            "parameters": {"httpMethod": method, "path": path, "responseMode": "responseNode", "options": {}}}


def ki(name, pos):
    return {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, name)), "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": pos,
            "parameters": {"method": "POST", "url": "https://api.openai.com/v1/chat/completions",
                           "authentication": "predefinedCredentialType", "nodeCredentialType": "openAiApi",
                           "sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify($json.request) }}",
                           "options": {"timeout": 300000}},
            "credentials": {"openAiApi": {"id": "", "name": "OpenAI account"}}}


def cnode(name, body, pos):
    return {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, name)), "name": name, "type": "n8n-nodes-base.code", "typeVersion": 2, "position": pos,
            "parameters": {"mode": "runOnceForAllItems", "language": "javaScript", "jsCode": code(body)}}


def respond(name, pos, html=None):
    p = {"respondWith": "firstIncomingItem", "options": {}}
    if html is not None:
        p = {"respondWith": "text", "responseBody": html,
             "options": {"responseHeaders": {"entries": [{"name": "Content-Type", "value": "text/html; charset=utf-8"}]}}}
    return {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, name)), "name": name, "type": "n8n-nodes-base.respondToWebhook", "typeVersion": 1.5, "position": pos, "parameters": p}


# Code-Knoten: jeder ruft genau einen Schritt des Kerns auf
C_R = "const r = cp.schritt1($('Entwurf anfordern').first().json.body);\nreturn [{ json: r }];"
C_P = "const prev = $('Auftrag Redakteur').first().json;\nreturn [{ json: cp.schritt2(prev.state, $input.first().json) }];"
C_F = "const prev = $('Belegprüfung + Auftrag Prüfer').first().json;\nreturn [{ json: cp.schritt3(prev.state, $input.first().json) }];"
C_A = "const prev = $('Auftrag Rückfragen-Agent').first().json;\nreturn [{ json: cp.schritt4(prev.state, $input.first().json) }];"
C_U1 = "const r = cp.ueberarbeiten1($('Kundenantwort einarbeiten').first().json.body);\nreturn [{ json: r }];"
C_U2 = "const prev = $('Auftrag Überarbeiter').first().json;\nreturn [{ json: cp.ueberarbeiten2(prev.state, $input.first().json) }];"

LIVE_APP = mit_config({"mode": "live", "demoDossier": DOSSIER})
nodes = [
    webhook("Antragsansicht öffnen", "GET", "zim-copilot", [0, -300]),
    respond("Ansicht ausliefern", [260, -300], html=LIVE_APP),

    webhook("Entwurf anfordern", "POST", "zim-copilot/entwurf", [0, 0]),
    cnode("Auftrag Redakteur", C_R, [220, 0]),
    ki("1 Redakteur", [440, 0]),
    cnode("Belegprüfung + Auftrag Prüfer", C_P, [660, 0]),
    ki("2 Fachlicher Prüfer", [880, 0]),
    cnode("Auftrag Rückfragen-Agent", C_F, [1100, 0]),
    ki("3 Rückfragen-Agent", [1320, 0]),
    cnode("Antragsentwurf zusammenstellen", C_A, [1540, 0]),
    respond("Entwurf zurückgeben", [1760, 0]),

    webhook("Kundenantwort einarbeiten", "POST", "zim-copilot/ueberarbeiten", [0, 300]),
    cnode("Auftrag Überarbeiter", C_U1, [220, 300]),
    ki("4 Überarbeiter", [440, 300]),
    cnode("Änderungen prüfen", C_U2, [660, 300]),
    respond("Vorschläge zurückgeben", [880, 300]),
]
chain = lambda *ns: {a: {"main": [[{"node": b, "type": "main", "index": 0}]]} for a, b in zip(ns, ns[1:])}
connections = {}
connections.update(chain("Antragsansicht öffnen", "Ansicht ausliefern"))
connections.update(chain("Entwurf anfordern", "Auftrag Redakteur", "1 Redakteur", "Belegprüfung + Auftrag Prüfer", "2 Fachlicher Prüfer",
                         "Auftrag Rückfragen-Agent", "3 Rückfragen-Agent", "Antragsentwurf zusammenstellen", "Entwurf zurückgeben"))
connections.update(chain("Kundenantwort einarbeiten", "Auftrag Überarbeiter", "4 Überarbeiter", "Änderungen prüfen", "Vorschläge zurückgeben"))
workflow = {"name": "Glasbox PoC v2 – ZIM-Antrags-Co-Pilot", "nodes": nodes, "connections": connections,
            "settings": {"executionOrder": "v1"}, "pinData": {}}
(HERE / "workflow.json").write_text(json.dumps(workflow, ensure_ascii=False, indent=1), encoding="utf-8")
(HERE / "app" / "copilot_live.html").write_text(LIVE_APP, encoding="utf-8")
print("workflow.json:", len(nodes), "Knoten")

# Offline-Demo aus aufgezeichneten Läufen
r1, r2 = HERE / "demo" / "runde1.json", HERE / "demo" / "runde2.json"
if r1.exists() and r2.exists():
    R1 = json.loads(r1.read_text(encoding="utf-8")); R2 = json.loads(r2.read_text(encoding="utf-8"))
    demo = mit_config({"mode": "demo", "runde1": R1, "runde2": R2, "demoFrageId": R2["antwort"]["frage_id"],
                       "demoAntwort": R2["antwort"]["text"], "demoDossier": DOSSIER})
    (HERE / "demo" / "copilot_demo.html").write_text(demo, encoding="utf-8")
    print("demo/copilot_demo.html geschrieben")
