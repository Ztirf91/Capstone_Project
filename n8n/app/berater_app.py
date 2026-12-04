"""Glasbox · ZIM-Co-Pilot – Oberfläche für den Berater (lokal).

Start:  streamlit run n8n/app/berater_app.py
Nutzt dieselbe Pipeline wie n8n (workflow.json über run_copilot.py). Projektdaten liegen lokal in n8n/app_daten/ (nicht im Repository).
"""
import datetime as dt
import html
import json
import re
import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foerdergebiet as fg  # noqa: E402
import grafik  # noqa: E402
import projekte as pj  # noqa: E402
import pm as pmod  # noqa: E402 – „pm“ heißt in seite_ergebnis schon das Projektmanagement des Laufs
import pm_ui  # noqa: E402

st.set_page_config(page_title="Glasbox · ZIM-Co-Pilot", page_icon="🔎", layout="wide")
st.markdown("""<style>
:root { --gb: #0f766e; }
.block-container { padding-top: 1.6rem; max-width: 1250px; }
h1, h2, h3 { color: #12312e; }
.gb-kopf { background: linear-gradient(90deg, #0f766e, #155e75); color: #fff; padding: 14px 20px; border-radius: 12px; margin-bottom: 14px; }
.gb-kopf b { font-size: 1.25rem; } .gb-kopf span { opacity: .85; }
.gb-chip { display:inline-block; background:#e6f4f1; color:#0f766e; font-weight:700; font-size:.8rem; padding:1px 8px; border-radius:99px; }
.gb-beleg { font-size:.85rem; color:#64748b; margin-top:3px; }
.gb-beleg summary { cursor:pointer; list-style:none; }
.gb-beleg summary::-webkit-details-marker { display:none; }
.gb-mehr { color:#0f766e; font-weight:600; white-space:nowrap; margin-left:4px; }
.gb-beleg[open] .gb-mehr, .gb-beleg[open] .gb-vorschau { display:none; }
.gb-beleg-voll { margin:6px 0 2px 0; padding:8px 10px; background:#f1f5f9; border-left:3px solid #0f766e; border-radius:6px; font-style:italic; color:#334155; line-height:1.45; }
.gb-karte { border: 1px solid #dde4e8; border-radius: 12px; padding: 14px 16px; background: #fff; height: 100%; }
.gb-karte h4 { margin: 0 0 4px 0; } .gb-klein { color: #5b6b73; font-size: .88rem; }
.gb-text { line-height: 1.72; font-size: 1.02rem; text-align: left; hyphens: manual; -webkit-hyphens: auto; color: #1f2933; max-width: 78ch; }
.gb-text p { margin: 0 0 .95em 0; }
.gb-text ul { margin: -.3em 0 1em 0; padding-left: 1.3em; }
.gb-text li { margin: 0 0 .35em 0; text-align: left; }
.gb-text li::marker { color: #0f766e; }
.gb-text strong.ap { color: #134e4a; }
.gb-tab { border-collapse: collapse; width: 100%; font-size: .9rem; margin-bottom: .6em; }
.gb-tab th { background: #e6f4f1; color: #134e4a; text-align: left; padding: 6px 8px; border-bottom: 2px solid #99d8cd; }
.gb-tab td { padding: 6px 8px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }
.gb-tab .offen { background: #fff1a8; border-radius: 3px; padding: 0 3px; }
.gb-text .best { background: #ccf3f3; border-radius: 3px; }
.gb-text .offen { background: #fff1a8; border-radius: 3px; }
.gb-text .pruef { text-decoration: underline wavy #d97706; text-underline-offset: 3px; }
.gb-text .beleg { border-bottom: 1px dotted #0f766e; }
.gb-text .quelle { border-bottom: 2px solid #2563eb; }
.gb-text .berater { border-bottom: 2px solid #7c3aed; background: rgba(124,58,237,.06); }
.gb-legende span { margin-right: 14px; font-size: .85rem; }
.nr { display: inline-block; min-width: 1.35em; padding: 0 .3em; border-radius: 9px; font-size: .72rem; font-weight: 700; text-align: center; color: #fff; margin-left: 2px; vertical-align: super; line-height: 1.35em; }
.nr-vorschlag { background: #0e9f9f; } .nr-quelle { background: #2563eb; } .nr-hinweis { background: #d97706; }
.gb-schritt { border: 1px solid #dde4e8; border-radius: 12px; padding: 12px 14px; background: #f8fbfb; height: 100%; }
.gb-schritt b { color: #0f766e; } .gb-pfeil { text-align: center; font-size: 1.6rem; color: #94a3b8; padding-top: 28px; }
.gb-prozess { display: grid; grid-template-columns: 1fr 28px 2.1fr 28px 1fr 28px 1fr; align-items: stretch; margin: 6px 0 4px 0; }
.gb-phase { border-radius: 14px; padding: 14px 12px 12px; background: #fff; border: 1px solid #dde4e8; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 4px; }
.gb-phase.ki { background: linear-gradient(160deg, #f0fdfa, #ecfeff); border-color: #99d5cf; }
.gb-icon { font-size: 1.7rem; line-height: 1; }
.gb-ph-titel { font-weight: 700; color: #12312e; font-size: .98rem; }
.gb-ph-text { color: #5b6b73; font-size: .84rem; line-height: 1.35; }
.gb-wer { margin-top: auto; font-size: .72rem; font-weight: 700; letter-spacing: .03em; text-transform: uppercase; padding: 2px 9px; border-radius: 99px; background: #eef2f4; color: #475569; }
.gb-phase.ki .gb-wer { background: #0f766e; color: #fff; }
.gb-verb { display: flex; align-items: center; justify-content: center; color: #94a3b8; font-size: 1.3rem; }
.gb-kette { display: flex; flex-direction: column; gap: 5px; margin: 6px 0 6px; width: 100%; }
.gb-stufe { display: grid; grid-template-columns: 78px 1fr; align-items: center; column-gap: 6px; }
.gb-stufe div { display: flex; flex-wrap: wrap; gap: 4px; }
.gb-stufe b { text-align: right; font-size: .72rem; color: #0f766e; text-transform: uppercase; letter-spacing: .03em; margin-right: 4px; }
.gb-stufe span { font-size: .76rem; background: #fff; border: 1px solid #b7dcd7; border-radius: 99px; padding: 2px 8px; color: #134e4a; white-space: nowrap; }
.gb-schleife { margin: 8px 3% 0; border: 2px dashed #b7dcd7; border-top: none; border-radius: 0 0 18px 18px; height: 16px; position: relative; }
.gb-schleife-text { text-align: center; color: #0f766e; font-size: .85rem; font-weight: 600; margin-top: 6px; }
.gb-vertrauen { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 14px; }
.gb-vertrauen div { flex: 1 1 200px; background: #f8fbfb; border-radius: 10px; padding: 8px 12px; font-size: .84rem; color: #334155; border-left: 3px solid #0f766e; }
.lv { display: flex; flex-direction: column; gap: 2px; border-left: 2px solid #dde4e8; margin-left: 10px; padding-left: 4px; }
.lv-zeile { display: grid; grid-template-columns: 26px 1fr auto; align-items: center; gap: 10px; padding: 7px 10px; border-radius: 10px; }
.lv-punkt { width: 20px; height: 20px; border-radius: 50%; margin-left: -18px; display: flex; align-items: center; justify-content: center; font-size: .75rem; font-weight: 700; background: #fff; border: 2px solid #cbd5e1; color: #fff; }
.lv-fertig .lv-punkt { background: #0f766e; border-color: #0f766e; }
.lv-aktiv { background: #ecfdf9; }
.lv-aktiv .lv-punkt { border-color: #0f766e; animation: lvpuls 1.4s ease-in-out infinite; }
.lv-wartet .lv-name { color: #94a3b8; }
.lv-name { font-weight: 600; color: #12312e; }
.lv-wer { font-weight: 500; font-size: .72rem; color: #5b6b73; background: #eef2f4; border-radius: 99px; padding: 1px 8px; margin-left: 6px; }
.lv-detail { font-size: .8rem; color: #5b6b73; text-align: right; }
.lv-aktiv .lv-detail { color: #0f766e; font-weight: 600; }
.lv-jetzt { border: 1px solid #99d5cf; background: linear-gradient(160deg, #f0fdfa, #ecfeff); border-radius: 14px; padding: 18px 20px; display: flex; flex-direction: column; gap: 6px; }
.lv-jetzt-titel { font-size: 1.5rem; font-weight: 800; color: #0f766e; }
.lv-wer2 { font-size: .75rem; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; color: #475569; }
.lv-jetzt p { margin: 4px 0; line-height: 1.5; }
@keyframes lvpuls { 0%, 100% { box-shadow: 0 0 0 0 rgba(15,118,110,.45); } 50% { box-shadow: 0 0 0 7px rgba(15,118,110,0); } }
@media (prefers-reduced-motion: reduce) { .lv-aktiv .lv-punkt { animation: none; } }
.gb-art { display: inline-block; font-size: .72rem; font-weight: 700; padding: 2px 9px; border-radius: 99px; background: #e0f2f1; color: #0f766e; margin-bottom: 6px; letter-spacing: .02em; }
</style>""", unsafe_allow_html=True)

STATUS = ["bestätigt", "Schätzung Kunde", "Benchmark", "offen"]
LZ_MAX = int((json.loads((pj.N8N / "knowledge" / "program" / "zim_foerderregeln.json").read_text(encoding="utf-8"))["regelwerke"][0].get("max_laufzeit_monate") or {}).get("wert") or 60)
ZUSTAENDIG = ["Geschäftsführung", "Entwicklung/Technik", "Kaufmännisch/Finanzen", "alle Fragen"]


def kopf(titel, unter=""):
    st.markdown(f'<div class="gb-kopf"><b>{html.escape(titel)}</b><br><span>{html.escape(unter)}</span></div>', unsafe_allow_html=True)


def projekt_waehlen():
    alle = pj.projekte()
    if not alle:
        return None
    namen = {k: pj.projekt(k).get("stammdaten", {}).get("firma", k) for k in alle}
    vorher = st.session_state.get("projekt")
    k = st.sidebar.selectbox("Projekt", alle, index=alle.index(vorher) if vorher in alle else 0, format_func=lambda x: namen[x])
    st.session_state["projekt"] = k
    sym, txt, _, _ = pj.ampel(k)
    st.sidebar.caption(f"{sym} {txt} · Stand {len(pj.laeufe(k))}" + (f" · 📥 {len(pj.input_offen(k))} neue Inputs" if pj.input_offen(k) else ""))
    return k


# =====================================================================================
def seite_projekte():
    kopf("Projekte", "Alle Anträge: wer ist am Zug, worauf warten wir, was steht als Nächstes an")
    with st.expander("🧭 So funktioniert der Co-Pilot", expanded=not st.session_state.get("hilfe_gesehen")):
        st.session_state["hilfe_gesehen"] = True
        stufen = [("Verstehen", ["🔍 Analyse", "🌐 Quellen"]), ("Schreiben", ["🔬 Technik", "📈 Markt"]), ("Schärfen", ["🔎 Nachrecherche", "⚖️ Gutachter", "✍️ Lektor", "✅ Prüfcode"])]
        kette = "".join(f'<div class="gb-stufe"><b>{n}</b><div>' + "".join(f"<span>{x}</span>" for x in xs) + "</div></div>" for n, xs in stufen)
        st.markdown(f"""<div class="gb-prozess">
<div class="gb-phase"><div class="gb-icon">📥</div><div class="gb-ph-titel">Input vom Kunden</div><div class="gb-ph-text">Treffen, Telefonat, E-Mail – sammeln</div><div class="gb-wer">Berater</div></div>
<div class="gb-verb">➜</div>
<div class="gb-phase ki"><div class="gb-icon">🤖</div><div class="gb-ph-titel">Co-Pilot schreibt den Antrag</div><div class="gb-ph-text">ca. 10 Minuten</div>
<div class="gb-kette">{kette}</div><div class="gb-wer">KI + Prüfcode</div></div>
<div class="gb-verb">➜</div>
<div class="gb-phase"><div class="gb-icon">✔️</div><div class="gb-ph-titel">Prüfen</div><div class="gb-ph-text">Vorschläge, Quellen und Hinweise abhaken</div><div class="gb-wer">Berater</div></div>
<div class="gb-verb">➜</div>
<div class="gb-phase"><div class="gb-icon">✉️</div><div class="gb-ph-titel">Fragen klären</div><div class="gb-ph-text">per E-Mail, Telefon oder im Treffen – wie der Kunde es möchte</div><div class="gb-wer">Kunde</div></div>
</div><div class="gb-schleife"></div><div class="gb-schleife-text">↻ neuer Input → Antrag aktualisieren – so oft wie nötig, bis er einreichungsreif ist</div>
<div class="gb-vertrauen"><div>🔒 <b>Nichts erfunden</b> – keine Fakten, Zahlen oder Quellen</div><div>🔗 <b>Alles belegt</b> – jede Quelle vom Code geprüft, jeder Satz nachvollziehbar</div><div>🧑‍💼 <b>Sie entscheiden</b> – Vorschläge sind markiert, nichts wird ohne Sie eingereicht</div></div>""", unsafe_allow_html=True)
    alle = pj.projekte()
    if not alle:
        st.info("Noch keine Projekte. Lege ein neues an oder lade den Testfall FaserKreis (synthetisch) mit ihrem letzten Ergebnis.")
        if st.button("Testfall FaserKreis laden", type="primary"):
            st.success("Angelegt: " + ", ".join(pj.demo_anlegen())); st.rerun()
    zu, regeln = pmod.abgeschlossene_projekte(), [r for r in pmod.erfahrung()["regeln"] if r["status"] == "aktiv"]
    tp = st.tabs([f"📂 Offene Anträge ({len(pmod.offene_projekte())})", f"📨 Eingereicht und KPIs ({len(zu)})", f"🧠 Lernen ({len(regeln)} Regeln)"])
    with tp[0]:
        if alle:
            pm_ui.uebersicht(H)
        with st.expander("➕ Neues Projekt anlegen"):
            with st.form("neu"):
                art = st.selectbox("Art des Antrags *", list(pj.ANTRAGSARTEN), format_func=lambda x: pj.ANTRAGSARTEN[x], help="Weitere Förderprogramme folgen.")
                c1, c2 = st.columns(2)
                firma = c1.text_input("Firma *")
                cc = c2.columns([1, 2]); plz = cc[0].text_input("PLZ *", max_chars=5); ort = cc[1].text_input("Ort *")
                besch = c1.number_input("Beschäftigte (inkl. verbundener Unternehmen)", min_value=1, max_value=100000, value=None, placeholder="noch unbekannt – leer lassen")
                frist = c2.date_input("Abgabefrist / Zieltermin (falls bekannt)", value=None, format="DD.MM.YYYY", help="Leer lassen, wenn noch unbekannt – später in der Projektplanung ergänzen.")
                antrag = c1.date_input("Geplantes Antragsdatum (falls bekannt)", value=None, format="DD.MM.YYYY", help="Leer lassen, wenn noch unbekannt – später in der Projektplanung ergänzen."); start = c2.date_input("Geplanter Projektstart (falls bekannt)", value=None, format="DD.MM.YYYY", help="Leer lassen, wenn noch unbekannt – später in der Projektplanung ergänzen.")
                lz = c1.number_input("Laufzeit (Monate)", min_value=1, max_value=LZ_MAX, value=None, placeholder="noch unbekannt – leer lassen", help=f"höchstens {LZ_MAX} Monate")
                if st.form_submit_button("Anlegen", type="primary") and firma.strip():
                    sd = {"firma": firma.strip(), "standort": ort.strip(), "plz": fg.plz_normalisieren(plz) or plz.strip(), "ort": ort.strip(), "beschaeftigte": besch or None, "laufzeit_monate": lz or None,
                          "antragsdatum": antrag.isoformat() if antrag else None, "projektstart": start.isoformat() if start else None}
                    k = pj.neues_projekt({x: y for x, y in sd.items() if y not in (None, "")}, frist.isoformat() if frist else None, art)
                    st.session_state["projekt"] = k; st.success("Projekt angelegt – jetzt den ersten Input (z. B. das Erstgespräch) erfassen."); st.switch_page(SEITEN["treffen"])
    with tp[1]:
        pm_ui.kpis(H)
    with tp[2]:
        pm_ui.lernen()


# =====================================================================================
LAUF_SCHRITTE = [
    # (Symbol, Name, wer, Protokoll-Merkmal, typische Dauer s, was gerade passiert)
    ("📂", "Projektakte", "Code", None, 5, "Die bisherige Projektakte und alle neuen Inputs (Treffen, Telefonate, E-Mails, Unterlagen, Entscheidungen) werden zusammengeführt. Jeder Kontakt wird ein eigenes Dokument mit Datum."),
    ("🔍", "Analyst", "KI", "  1 Analyst", 40, "Liest alle Unterlagen des Kunden und erstellt den Projekt-Steckbrief: Ziel, Zielwerte, Ansatz, Anwendung – jeweils mit wörtlichem Beleg. Er findet Lücken, Warnsignale und formuliert Suchanfragen nach konkreten Kennzahlen."),
    ("🌐", "Websuche", "KI + Internet", "  1a Websuche", 40, "Sucht im Internet gezielt nach den gesuchten Kennzahlen – bei Behörden, Instituten, Verbänden, Beratungshäusern und in der Fachpresse. Firmennamen verlassen das System nicht."),
    ("✅", "Quellenprüfung", "Code", "  1a Recherche:", 30, "Ruft jede gefundene Seite bzw. jedes PDF selbst ab und prüft, ob das Zitat wörtlich dort steht. Nur dann wird die Quelle zitierfähig; dazu werden wörtliche Auszüge als Fachmaterial gesichert."),
    ("🧭", "Strategie", "KI", "  1b Strategy", 55, "Legt die Argumentationslinie fest: Was ist der Kern der Innovation, womit überzeugt der Antrag den Gutachter, was gehört in welchen Abschnitt."),
    ("🔬", "Fachexperte", "KI · 10 parallel", "  2a Technischer Fachexperte", 70, "Schreibt Teil A (A1–A9) und den Arbeitsplan C – jeden Abschnitt in einem eigenen Aufruf, mit Belegen für jeden Faktensatz."),
    ("📈", "Marktanalyst", "KI · 4 parallel", "  2b Marktanalyst", 40, "Schreibt Teil B (Markt, Kundennutzen, Markteinführung, Erfolgsziele). Rechnungen liefert er als Formel – der Code rechnet sie nach."),
    ("🔎", "Nachrecherche", "KI + Internet", "  2c Nachrecherche geprüft", 40, "Sucht Quellen für die Lücken, die beim Schreiben aufgefallen sind; der Code prüft jedes Zitat."),
    ("⚖️", "Gutachter", "KI", "  3 Reviewer", 30, "Bewertet den Entwurf wie ein ZIM-Gutachter: Note je Kriterium, Einwände, Abweichungen vom Projekt."),
    ("✍️", "Lektor", "KI", "  4 Editor", 100, "Überarbeitet den ganzen Antrag: roter Faden, Einwände umsetzen, Floskeln streichen, offene Stellen mit neuen Quellen schließen."),
    ("🧮", "Prüfcode & Fragen", "Code + KI", "LangSmith-Trace", 40, "Prüft jeden Satz (Zitat, Zahl, Quelle), rechnet, gleicht die offenen Fragen mit den neuen Notizen ab, bündelt die Fragen an den Kunden und erzeugt Word-Antrag, Beraterbericht und Projektakte."),
]


def lauf_ansicht(log, start_iso):
    """Zeitstrahl des laufenden Durchlaufs: erledigt / läuft / wartet, mit Details aus dem Protokoll."""
    try:
        sek = (__import__("datetime").datetime.now() - __import__("datetime").datetime.fromisoformat(start_iso)).total_seconds()
    except Exception:  # noqa: BLE001
        sek = 0
    zeilen = log.splitlines()
    fertig = [i == 0 or any(z.startswith(s[3]) for z in zeilen) for i, s in enumerate(LAUF_SCHRITTE)]
    geschaetzt = not any(fertig[1:]) and sek > 60  # Protokoll noch leer (gepuffert) → nach Zeit schätzen
    if geschaetzt:
        summe, fertig = 0, []
        for s in LAUF_SCHRITTE:
            summe += s[4]; fertig.append(sek >= summe)
    else:  # erledigte Schritte sind lückenlos bis zum letzten erledigten
        letzter = max(i for i, f in enumerate(fertig) if f)
        fertig = [i <= letzter for i in range(len(LAUF_SCHRITTE))]
    aktuell = next((i for i, f in enumerate(fertig) if not f), len(LAUF_SCHRITTE) - 1)

    def detail(i):
        s = LAUF_SCHRITTE[i]
        z = next((z for z in zeilen if s[3] and z.startswith(s[3])), "")
        if i == 3 and z:
            m = re.search(r"(\d+) Kandidaten", z); return f"{m.group(1)} zitierfähige Quellen" if m else ""
        if i in (5, 6):
            ab = [z for z in zeilen if "abschnittsweise" in z]
            k = 0 if i == 5 else 1
            if len(ab) > k:
                woerter = re.findall(r"([A-C]\d?) (\d+) W\.", ab[k])
                return " · ".join(f"{a} {w}" for a, w in woerter) + " Wörter" if woerter else ""
        if i == 7 and z:
            m = re.search(r"(\d+) Fundstellen, (\d+) neue", z); return f"{m.group(2)} neue Quellen" if m else ""
        m = re.search(r": (\d+) s,", z)
        return f"{m.group(1)} s" if m else ""

    zeilen_html = ""
    for i, s in enumerate(LAUF_SCHRITTE):
        zustand = "fertig" if fertig[i] else ("aktiv" if i == aktuell else "wartet")
        marke = {"fertig": "✓", "aktiv": "", "wartet": ""}[zustand]
        d = detail(i) if zustand == "fertig" and not geschaetzt else ""
        zeilen_html += (f'<div class="lv-zeile lv-{zustand}"><div class="lv-punkt">{marke}</div>'
                        f'<div class="lv-name">{s[0]} {html.escape(s[1])} <span class="lv-wer">{html.escape(s[2])}</span></div>'
                        f'<div class="lv-detail">{html.escape(d) if d else ("läuft …" if zustand == "aktiv" else "")}</div></div>')
    s = LAUF_SCHRITTE[aktuell]
    rest = max(0, sum(x[4] for x in LAUF_SCHRITTE) - sek)
    links, rechts = st.columns([3, 2], gap="large")
    links.markdown(f'<div class="lv">{zeilen_html}</div>', unsafe_allow_html=True)
    rechts.markdown(f"""<div class="lv-jetzt"><div class="gb-klein">Gerade passiert · Schritt {aktuell + 1} von {len(LAUF_SCHRITTE)}{' (geschätzt)' if geschaetzt else ''}</div>
<div class="lv-jetzt-titel">{s[0]} {html.escape(s[1])}</div><div class="lv-wer2">{html.escape(s[2])}</div>
<p>{html.escape(s[5])}</p>
<div class="gb-klein">Läuft seit {int(sek // 60)}:{int(sek % 60):02d} Min. · noch etwa {max(1, round(rest / 60))} Min.</div></div>""", unsafe_allow_html=True)
    if geschaetzt:
        rechts.caption("Das Protokoll dieses Laufs kommt erst am Ende – der Stand ist nach der Zeit geschätzt. Ab dem nächsten Lauf live.")
    return sum(fertig) / len(fertig)


def seite_treffen():
    """Neuer Input vom Kunden: Treffen, Telefonate und E-Mails sammeln und gezielt einarbeiten."""
    k = projekt_waehlen()
    if not k:
        st.info("Bitte zuerst ein Projekt anlegen."); return
    p, e = pj.projekt(k), pj.ergebnis(k)
    kopf(f"Neuer Input vom Kunden – {p['stammdaten'].get('firma', k)}", "Treffen, Telefonate und E-Mails erfassen – sammeln und gezielt in den Antrag einarbeiten")
    status = pj.lauf_status(k)
    if status:
        zustand, fort, erledigt, log = status
        if zustand == "läuft":
            st.markdown("#### 🤖 Der Co-Pilot arbeitet am Antrag")
            anteil = lauf_ansicht(log, (pj.lauf_aktiv(k) or {}).get("start", ""))
            st.progress(min(0.99, max(0.02, anteil)))
            time.sleep(5); st.rerun()
        elif zustand == "fertig":
            st.success("Fertig – der Antrag ist aktualisiert."); st.page_link(SEITEN["ergebnis"], label="→ Ergebnis prüfen", icon="✅")
        else:
            st.error("Der Lauf ist abgebrochen.")
            st.code(log[-2500:])
            if "insufficient_quota" in log or "credits" in log:
                st.warning("OpenAI meldet kein Guthaben – bitte im OpenAI-Konto Guthaben aufladen.")
            if st.button("Fehler quittieren"):
                pj.lauf_verwerfen(k); st.rerun()
        return
    if st.session_state.get("_input_meldung"):
        st.success(st.session_state.pop("_input_meldung"))
    offene = (e or {}).get("projektmanagement", {}).get("offene_fragen", [])
    kontakte = [x.get("name") for x in (p.get("kontakte") or []) if x.get("name")]
    links, rechts = st.columns([3, 2], gap="large")

    # ---- 1) Input erfassen (wird gesammelt, noch kein Lauf) ----
    with links:
        st.markdown("#### ➕ Input erfassen")
        art = st.radio("Kanal", list(pj.KANAELE), horizontal=True, format_func=lambda a: f"{pj.KANAELE[a]} {a}", key="in_art")
        with st.form("input", clear_on_submit=True):
            c1, c2 = st.columns(2)
            datum = c1.date_input("Datum", format="DD.MM.YYYY")
            von = c2.selectbox("Mit / von", kontakte + ["anderer Ansprechpartner"], index=0 if kontakte else None, placeholder="Ansprechpartner") if kontakte else c2.text_input("Mit / von")
            text = st.text_area({"Treffen": "Notizen zum Treffen", "Telefonat": "Notizen zum Telefonat", "E-Mail": "E-Mail-Text (einfach einfügen)"}[art], height=170,
                                placeholder={"E-Mail": "Antwortmail des Kunden hier einfügen …"}.get(art, "Frei, so wie notiert …"))
            antworten = {}
            if offene:
                eing = pj.antworten_eingegangen(k)
                with st.expander(f"Antworten auf offene Fragen zuordnen (optional, {len(offene)} offen)"):
                    st.caption("Was der Kunde zu einer offenen Frage gesagt oder geschrieben hat – dann gilt die Frage nach dem Einarbeiten als beantwortet.")
                    for q in sorted(offene, key=lambda x: x.get("prioritaet", 3)):
                        antworten[q["id"]] = st.text_area(f"{q['id']} · {q['frage']}" + (f"  (Antwort liegt schon vor: {eing[q['id']]})" if q["id"] in eing else ""), key="a_" + q["id"], height=68)
            dateien = st.file_uploader("Anlagen: Unterlagen (txt, md, docx, pdf) und Bilder (png, jpg) – Bilder landen im Reiter „Abbildungen“", accept_multiple_files=True,
                                       type=["txt", "md", "docx", "pdf", "png", "jpg", "jpeg", "gif", "webp", "bmp"])
            if st.form_submit_button("➕ Input speichern", type="primary"):
                ist_bild = lambda d: d.name.lower().rsplit(".", 1)[-1] in ("png", "jpg", "jpeg", "gif", "webp", "bmp")
                teile, fehler = [], []
                for d in [d for d in (dateien or []) if not ist_bild(d)]:
                    try:
                        teile.append(f"[{d.name}]\n" + pj.text_aus_datei(d.name, d.getvalue()))
                    except Exception as ex:  # noqa: BLE001 – eine unlesbare Datei soll nicht die ganze Seite abbrechen
                        fehler.append(f"{d.name}: {ex}")
                bilder = [d for d in (dateien or []) if ist_bild(d)]
                teile += [f"[Abbildung des Kunden: {d.name} – im Reiter „Abbildungen“ einem Abschnitt zuordnen]" for d in bilder]
                unterl = "\n\n".join(teile)
                if fehler:
                    st.error("Nicht lesbar: " + "; ".join(fehler))
                elif not (text.strip() or any(t.strip() for t in antworten.values()) or unterl.strip()):
                    st.warning("Kein Inhalt eingetragen.")
                else:
                    firma_ = (pj.projekt(k) or {}).get("stammdaten", {}).get("firma", "")
                    for d in bilder:
                        titel_ = re.sub(r"[_-]+", " ", d.name.rsplit(".", 1)[0]).strip()
                        pj.abbildung_hinzufuegen(k, d.getvalue(), d.name, "", titel_, firma_, "Kunde", eingang=f"{art} vom {datum:%d.%m.%Y}")
                    pj.input_hinzufuegen(k, art, datum.isoformat(), text, antworten, von or "", unterl)
                    st.session_state["_input_meldung"] = (f"{pj.KANAELE[art]} {art} vom {datum:%d.%m.%Y} gespeichert – wird beim nächsten Einarbeiten berücksichtigt."
                                                          + (f" {len(bilder)} Bild(er) liegen im Reiter „Abbildungen“ zum Zuordnen bereit." if bilder else ""))
                    st.rerun()

    # ---- 2) Gesammelt + 3) Einarbeiten ----
    with rechts:
        offen_in = pj.input_offen(k)
        st.markdown(f"#### 📥 Gesammelt, noch nicht eingearbeitet ({len(offen_in)})")
        if not offen_in:
            st.caption("Noch nichts gesammelt.")
        for x in sorted(offen_in, key=lambda x: x["datum"]):
            with st.container(border=True):
                c1, c2 = st.columns([5, 1])
                c1.markdown(f"**{pj.KANAELE.get(x['art'], '•')} {x['art']}** · {dt.date.fromisoformat(x['datum']):%d.%m.%Y}" + (f" · {html.escape(x['von'])}" if x.get("von") else "")
                            + (f"<br><span class='gb-klein'>{html.escape(x['text'][:160])}{'…' if len(x['text']) > 160 else ''}</span>" if x.get("text") else "")
                            + (f"<br><span class='gb-klein'>beantwortet: {', '.join(x['antworten'])}</span>" if x.get("antworten") else "")
                            + ("<br><span class='gb-klein'>📎 Unterlagen</span>" if x.get("unterlagen") else ""), unsafe_allow_html=True)
                if c2.button("", icon=":material/delete:", key=f"del_{x['id']}", help="Input löschen"):
                    pj.input_loeschen(k, x["id"]); st.rerun()
        st.markdown("#### 🔄 In den Antrag einarbeiten")
        ueb, freig = pj.uebernahme_text(k)
        dazu = ([f"{len(offen_in)} Inputs"] if offen_in else []) + ([f"{ueb.count(chr(10)) + 1} Entscheidungen zu Vorschlägen"] if ueb else []) \
            + ([f"Quellen {freig}"] if freig else []) + (["Fassung des Beraters"] if pj.berater_texte(k) else [])
        st.caption("Ein Lauf für alles Gesammelte – nicht für jede Mail einzeln. Übernommen werden: " + (", ".join(dazu) if dazu else "nichts Neues") + ".")
        quellen = st.text_area("Selbst recherchierte Quellen (optional, Quelle + wörtlicher Auszug)", height=70, key="in_quellen")
        if st.button(f"🔄 Antrag aktualisieren ({len(offen_in)} Inputs · ca. 6–10 Min.)", type="primary", disabled=not (offen_in or ueb or quellen.strip()), use_container_width=True):
            pj.starte_lauf_aus_eingang(k, quellen)
            st.rerun()


# =====================================================================================
def kandidat_fuer(zitat, kandidaten):
    z = re.sub(r"\s+", " ", str(zitat or "")).lower()[:40]
    if len(z) < 10:
        return None
    for kd in kandidaten:
        if z in re.sub(r"\s+", " ", (kd.get("titel", "") + " " + (kd.get("abstract") or "") + " " + (kd.get("zitat_geprueft") or "") + " " + (kd.get("auszug") or ""))).lower():
            return kd
    return None


SB_ARTEN = ["Ausgangslage", "Ziel", "Zielwert", "Ansatz", "Tätigkeit", "Anwendung", "Abgrenzung"]
SB_KOPF = {"Ausgangslage": ("🧭", "Ausgangslage"), "Ziel": ("🎯", "Ziel"), "Zielwert": ("📏", "Zielwerte"), "Ansatz": ("⚙️", "Technischer Ansatz"),
           "Tätigkeit": ("🧩", "Arbeitspakete und Tätigkeiten"), "Anwendung": ("🏭", "Anwendung und Kunden"), "Abgrenzung": ("↔️", "Abgrenzung zum Stand der Technik")}


def dok_lesbar(did, dokumente):
    """Dokument-Kürzel → verständlicher Name, z. B. N1 → „Gesprächsnotizen, Treffen 1“, P → „Projektplanung“."""
    did = str(did or "").strip()
    fest = {"M": "Stammdaten", "P": "Projektplanung", "R1": "Freigegebene Quellen", "K": "Recherchierte Quellen", "S": "Bestätigter Steckbrief"}
    if did in fest:
        return fest[did]
    d = next((x for x in dokumente if x.get("id") == did), None)
    if d:
        t = re.sub(r"\s*\(Treffen (\d+)[^)]*\)", r", Treffen \1", d.get("titel", did))
        return re.sub(r"(\d{4})-(\d{2})-(\d{2})", r"\3.\2.\1", re.sub(r"\s*–.*$", "", t))
    return {"N": "Gesprächsnotizen", "U": "Unterlagen des Kunden", "B": "Fassung des Beraters"}.get(did[:1], did or "Angabe des Beraters")


def beleg_lesbar(beleg, dokumente):
    """„N1/R1: „Zitat““ → („Gesprächsnotizen, Treffen 1 · Freigegebene Quellen“, „Zitat“)"""
    m = re.match(r"^\s*([A-Z][A-Z0-9]*(?:\s*[/,]\s*[A-Z][A-Z0-9]*)*)\s*:\s*(.*)$", str(beleg or ""), re.S)
    if not m:
        return (str(beleg or "Angabe des Beraters"), "")
    namen = " · ".join(dict.fromkeys(dok_lesbar(x, dokumente) for x in re.split(r"\s*[/,]\s*", m.group(1))))
    return namen, m.group(2).strip().strip("„“\"")


def steckbrief_bearbeiten(basis, dokumente, k):
    """Bearbeiten in Karten wie in der Ansicht: je Punkt ein Textfeld, Papierkorb, „＋ ergänzen“ je Gruppe.
    Arbeitskopie in der Sitzung; geänderte Punkte → „vom Berater angepasst“, neue → „vom Berater ergänzt“."""
    key = f"sb_entwurf_{k}"
    if key not in st.session_state:
        st.session_state[key] = [{**x, "_id": i, "_orig": x.get("inhalt", "")} for i, x in enumerate(basis)]
    entwurf = st.session_state[key]
    naechste = lambda: max([x["_id"] for x in entwurf] + [0]) + 1
    st.caption("Texte direkt ändern · Papierkorb entfernt einen Punkt · „＋ ergänzen“ fügt einen Punkt hinzu. Geänderte und neue Punkte gelten als Angabe des Beraters.")
    spalten = st.columns(2, gap="medium")
    for n, art in enumerate(SB_ARTEN):
        icon, titel = SB_KOPF[art]
        with spalten[n % 2]:
            with st.container(border=True):
                st.markdown(f"<div style='font-weight:700;color:#0f766e'>{icon} {titel}</div>", unsafe_allow_html=True)
                for x in [y for y in entwurf if y.get("art") == art]:
                    c1, c2 = st.columns([11, 1])
                    neu = c1.text_area(titel, x.get("inhalt", ""), key=f"sbt_{k}_{x['_id']}", label_visibility="collapsed",
                                       height=max(68, 34 + 22 * (len(x.get("inhalt", "")) // 70 + 1)), placeholder="Neuer Punkt …")
                    x["inhalt"] = neu.strip()
                    if x.get("neu"):
                        c1.caption("✏️ vom Berater ergänzt")
                    elif x["inhalt"] != (x.get("_orig") or "").strip():
                        c1.caption("✏️ geändert – gilt als Angabe des Beraters")
                    else:
                        quelle, zitat = beleg_lesbar(x.get("beleg"), dokumente)
                        c1.markdown(beleg_html(quelle, zitat if zitat != x["inhalt"] else ""), unsafe_allow_html=True)
                    if c2.button("", icon=":material/delete:", key=f"sbd_{k}_{x['_id']}", help="Punkt entfernen"):
                        entwurf.remove(x); st.rerun()
                if st.button(f"＋ {titel} ergänzen", key=f"sba_{k}_{art}", type="tertiary"):
                    entwurf.append({"art": art, "inhalt": "", "beleg": "vom Berater ergänzt", "_id": naechste(), "_orig": "", "neu": True}); st.rerun()
    return [{"art": x["art"], "inhalt": x["inhalt"],
             "beleg": "vom Berater ergänzt" if x.get("neu") else (x.get("beleg") if x["inhalt"] == (x.get("_orig") or "").strip() else "vom Berater angepasst")}
            for x in entwurf if x.get("inhalt")]


def beleg_html(quelle, zitat, kurz=160):
    """Beleg unter einem Steckbrief-Punkt: kurzes Zitat ganz, langes zum Aufklappen (voller Text)."""
    q = html.escape(quelle)
    if not zitat:
        return f'<div class="gb-klein" style="margin-top:3px">📎 {q}</div>'
    if len(zitat) <= kurz:
        return f'<div class="gb-klein" style="margin-top:3px">📎 {q} – <i>„{html.escape(zitat)}“</i></div>'
    return (f'<details class="gb-beleg"><summary>📎 {q}<span class="gb-vorschau"> – <i>„{html.escape(zitat[:kurz].rsplit(" ", 1)[0])} …“</i></span> '
            f'<span class="gb-mehr">ganzen Text zeigen</span></summary><div class="gb-beleg-voll">„{html.escape(zitat)}“</div></details>')


def kopier_knopf(label, text, key):
    """Knopf, der den Text in die Zwischenablage legt (Streamlit-Komponenten dürfen clipboard-write)."""
    import streamlit.components.v1 as components
    components.html(f"""<button id="b" style="font:14px sans-serif;padding:7px 14px;border:1px solid #cbd5e1;border-radius:8px;background:#fff;cursor:pointer;width:100%">📋 {html.escape(label)}</button>
<script>const t={json.dumps(text)};const b=document.getElementById('b');
b.onclick=async()=>{{try{{await navigator.clipboard.writeText(t);}}catch(e){{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();}}
b.textContent='✓ Kopiert';setTimeout(()=>b.textContent='📋 {html.escape(label)}',1800);}};</script>""", height=44)


NOTE_PUNKTE = {"stark": 3, "ausreichend": 2, "schwach": 1, "fehlt": 0}
NOTE_FARBE = {"stark": "#0f766e", "ausreichend": "#ca8a04", "schwach": "#ea580c", "fehlt": "#b91c1c"}
KRIT_ICON = {"Innovationshöhe": "💡", "Technisches Risiko": "⚠️", "Stand der Technik": "📚", "Zielparameter": "🎯",
             "Lösungsweg & Arbeitsplan": "🗺️", "Wirtschaftliche Verwertung": "💶", "Förderkonformität": "📋"}
FF_STIL = {"voraussichtlich förderfähig": ("#ecfdf5", "#0f766e", "✅"), "unklar": ("#fefce8", "#a16207", "🟡"), "kritisch": ("#fef2f2", "#b91c1c", "⛔")}


WOERTER_JE_SEITE = 345   # gemessen am Word-Export (Arial 10,5 pt, 1,25-zeilig, Blocksatz): ThermoLogik Stand 2 = 5.875 Wörter → 18 Seiten inkl. Deckblatt
SEITEN_ZIEL = 20


def seiten_schaetzung(woerter, mit_planung=False):
    """Seiten im Word-Antrag (Schätzung): Deckblatt + Fließtext (+ etwa 2 Seiten Planungstabellen, sobald die Projektplanung steht)."""
    return round(1 + woerter / WOERTER_JE_SEITE + (2 if mit_planung else 0))


def stand_kennzahlen(k, p, e):
    """Kennzahlen eines Standes – für die aktuelle Fassung und den Verlauf über alle Stände."""
    bew = e.get("bewertung") or []
    ff = (e.get("foerderfaehigkeit") or {}).get("einschaetzung", "")
    aus = [x for a in e.get("abschnitte", []) for x in a.get("aussagen", []) if not x.get("gesperrt") and x.get("satz", "") in a.get("antragstext", "")]
    hin = lambda t: sum(1 for x in aus if any(t(h) for h in x.get("hinweise") or []))
    woerter = sum(len(re.sub(r"\[OFFEN[^\]]*\]", " ", a.get("antragstext", "")).split()) for a in e.get("abschnitte", []))
    pm = e.get("projektmanagement") or {}
    erledigt = set(p.get("einwaende_erledigt") or [])
    return {"nr": pm.get("runde"), "datum": pm.get("datum", ""), "input": pm.get("neues_material") or [],
            "punkte": sum(NOTE_PUNKTE.get(b.get("note"), 0) for b in bew), "maximal": 3 * len(bew) or 21,
            "noten": {b.get("kriterium"): b.get("note") for b in bew}, "n_stark": sum(b.get("note") == "stark" for b in bew), "n_krit": len(bew),
            "ff": ff, "ki_klang": hin(lambda h: "Klingt nach KI-Text" in h), "berichtsstil": hin(lambda h: h.startswith("Berichtsstil")),
            "offene_stellen": (e.get("checks") or {}).get("offen", 0), "fragen_offen": len(pm.get("offene_fragen") or []),
            "fragen_beantwortet": sum(1 for q in pm.get("fragen_alle") or [] if q.get("status") == "beantwortet"),
            "einwaende_offen": sum((x.get("abschnitt_id", "") + "|" + x.get("einwand", ""))[:200] not in erledigt for x in e.get("einwaende") or []),
            "woerter": woerter, "seiten": seiten_schaetzung(woerter, bool(pj.planung(k)))}


def erfolge(verlauf_kz, einreichbar, exzellent):
    """Abzeichen – freigeschaltet, sobald ein Stand die Bedingung einmal erreicht hat."""
    jetzt = verlauf_kz[-1]
    jemals = lambda f: any(f(x) for x in verlauf_kz)
    return [
        ("🚀", "Erster Entwurf", "Der Co-Pilot hat einen ersten Antrag geschrieben", bool(verlauf_kz)),
        ("🔁", "Im Takt", "Mindestens zwei Stände – der Antrag wächst mit dem Input des Kunden", len(verlauf_kz) >= 2),
        ("💬", "Kunde liefert", "5 Fragen an den Kunden beantwortet", jetzt["fragen_beantwortet"] >= 5),
        ("🎯", "Erstes „stark“", "Ein Kriterium erreicht die Bestnote", jemals(lambda x: x["n_stark"] >= 1)),
        ("🧹", "Klingt menschlich", "Keine KI-Muster und kein Berichtsstil im Text", jetzt["ki_klang"] == 0 and jetzt["berichtsstil"] == 0),
        ("📏", "Zielumfang", f"Rund {SEITEN_ZIEL} Seiten erreicht", jetzt["seiten"] >= SEITEN_ZIEL - 2),
        ("✅", "Förderfähig", "Gutachter-Assistent: voraussichtlich förderfähig", jetzt["ff"] == "voraussichtlich förderfähig"),
        ("⭐", "Alle stark", "Alle 7 Kriterien mit „stark“ bewertet", jetzt["n_krit"] > 0 and jetzt["n_stark"] == jetzt["n_krit"]),
        ("📨", "Einreichbar", "Alle Punkte der Einreichungs-Checkliste erfüllt", einreichbar),
        ("🏆", "Exzellent", "Alle sechs Stufen zur Exzellenz erfüllt", exzellent),
    ]


def verlauf_ansicht(verlauf_kz):
    """Verlauf je Aktualisierung: nach welchem Input steht der Antrag bei welchem Score und welcher Wortzahl."""
    def delta(x, v, f):
        if not v or x[f] == v[f]:
            return ""
        mehr = x[f] > v[f]
        betrag = f"{abs(x[f] - v[f]):,}".replace(",", ".")
        return f" <span style='color:{'#0f766e' if mehr else '#b91c1c'};font-weight:700'>{'▲ +' if mehr else '▼ −'}{betrag}</span>"
    zeilen = ""
    for i, x in enumerate(verlauf_kz):
        v = verlauf_kz[i - 1] if i else None
        woerter_txt = f"{x['woerter']:,}".replace(",", ".")
        zeilen += (f"<tr><td><b>Stand {x['nr']}</b><br><span class='gb-klein'>{html.escape(str(x['datum']))}</span></td>"
                   f"<td>{html.escape(', '.join(x['input']) or '–')}</td>"
                   f"<td style='text-align:right;white-space:nowrap'><b>{x['punkte']}</b> / {x['maximal']}{delta(x, v, 'punkte')}</td>"
                   f"<td style='text-align:right;white-space:nowrap'><b>{woerter_txt}</b>{delta(x, v, 'woerter')}</td></tr>")
    st.markdown("<table class='gb-tab'><tr><th>Aktualisierung</th><th>Neuer Input</th><th style='text-align:right'>Gutachter-Punkte</th>"
                f"<th style='text-align:right'>Wörter</th></tr>{zeilen}</table>", unsafe_allow_html=True)


def personalplanung_ansicht(pl, bild, k):
    """Teil C, Unterabschnitt Personalplanung: Grafik Personaleinsatz je Person und AP, darunter die Qualifikationen."""
    zeilen = pj.personal_zeilen(pl)
    if not zeilen:
        return
    st.markdown("##### Personalplanung")
    pm_gesamt = f"{sum(z[2] for z in zeilen):g}".replace(".", ",")
    st.caption(f"Das Vorhaben wird mit {len(zeilen)} Mitarbeitenden und insgesamt {pm_gesamt} Personenmonaten umgesetzt.")
    if bild:
        nr_b, x_b = bild
        st.image(str(pj.ordner(k) / "abbildungen" / x_b["datei"]), use_container_width=True,
                 caption=f"Abbildung {nr_b}: {x_b['titel']} (Quelle: {x_b['quelle']})")
    offen = "<span class='offen'>[OFFEN: Angabe des Unternehmens]</span>"
    body = ""
    for pe, je, summe in zeilen:
        name, rolle = pj.person_name(pe)
        body += (f"<tr><td><b>{html.escape(name)}</b><br><span class='gb-klein'>{html.escape(rolle)}</span></td>" if name else f"<tr><td>{html.escape(rolle)}</td>")
        body += (f"<td>{html.escape(pe['qualifikation']) if str(pe.get('qualifikation') or '').strip() else offen}</td>"
                 f"<td style='white-space:nowrap'>{str(summe).replace('.', ',')} PM · {', '.join(a for a, v in je.items() if v)}</td></tr>")
    st.markdown(f"<table class='gb-tab'><tr><th>Person / Funktion</th><th>Qualifikation</th><th>Einsatz</th></tr>{body}</table>", unsafe_allow_html=True)
    st.caption("Namen und Qualifikationen liefert der Kunde (Projektplanung → Personal). Diese Angaben stehen im Antrag und können geprüft werden.")


def ausschoepfung(r):
    """Ergänzt die Grenzen der Richtlinie (foerdergrenzen): Kosten, die womöglich übersehen wurden – nur ansetzen, was real anfällt und der Kunde bestätigt."""
    ueb = r.get("uebersehen") or []
    if not ueb:
        return
    st.markdown("##### 🎯 Möglicherweise übersehene Kosten")
    for x in ueb:
        st.markdown(f"- {html.escape(x['text'])} <span class='gb-klein'>{html.escape(x.get('fundstelle', ''))}</span>", unsafe_allow_html=True)
    st.caption("Hier liegt die Beraterkompetenz: den Rahmen der Richtlinie ausschöpfen – aber nur mit Kosten, die real anfallen, projektbezogen begründet sind "
               "und die der Kunde bestätigt. Diese Punkte gehen automatisch als Fragen an den Kunden.")


KAT_NAME = {"material": "Material", "geraet": "Gerät (Nutzung)", "reise": "Reise", "sonstige": "Sonstiges", "auftrag": "Auftrag an Dritte"}


def kostenvorschlaege_offen(k, pl):
    """Sach- und Fremdkosten, die der Fachexperte im letzten Lauf vorgeschlagen hat und die noch nicht in der Planung stehen."""
    e = pj.ergebnis(k) or {}
    schon = {str(kk.get("bezeichnung", "")).strip().lower() for a in (pl or {}).get("arbeitspakete", []) for kk in a.get("kosten", [])}
    abgelehnt = set(((pj.projekt(k) or {}).get("kostenvorschlaege_abgelehnt")) or [])
    return [x for x in e.get("kostenvorschlaege") or [] if str(x.get("bezeichnung", "")).strip().lower() not in schon | abgelehnt]


def kostenvorschlaege_ansicht(k, pl, vorschlaege):
    """Vorschläge übernehmen (als Benchmark bzw. Schätzung Kunde – mit dem Kunden abstimmen) oder verwerfen."""
    if not vorschlaege:
        return
    aps = [a["id"] for a in (pl or {}).get("arbeitspakete", [])]
    st.markdown("**💡 Vorschläge des Co-Piloten** – realistische Sach- und Fremdkosten für den Arbeitsplan, die der Kunde oft übersieht. "
                "Übernommene Posten stehen als „Benchmark“ in der Tabelle und müssen mit dem Kunden abgestimmt werden.")
    if not aps:
        st.info("Zum Übernehmen zuerst die Arbeitspakete im Reiter „Arbeitsplan“ anlegen.")
    summe = sum(x.get("betrag_eur") or 0 for x in vorschlaege)
    for i, x in enumerate(vorschlaege):
        c1, c2, c3, c4 = st.columns([5, 2, 2, 2])
        c1.markdown(f"**{html.escape(x.get('bezeichnung', ''))}** <span class='gb-klein'>· {KAT_NAME.get(x.get('kategorie'), x.get('kategorie'))}"
                    f"{' · Kundenangabe' if x.get('herkunft') == 'Kundenangabe' else ''}</span><br><span class='gb-klein'>{html.escape(x.get('herleitung', ''))}</span>",
                    unsafe_allow_html=True)
        betrag_txt = "–" if x.get("betrag_eur") is None else f"{x['betrag_eur']:,.0f} €".replace(",", ".")
        c2.markdown(f"<div style='text-align:right;font-weight:700;padding-top:4px'>{betrag_txt}</div>", unsafe_allow_html=True)
        ap = c3.selectbox("AP", aps or ["–"], index=(aps.index(x["ap"]) if x.get("ap") in aps else 0), key=f"kv_ap_{i}", label_visibility="collapsed", disabled=not aps)
        b1, b2 = c4.columns(2)
        if b1.button("", icon=":material/add:", key=f"kv_ok_{i}", help="In die Planung übernehmen", disabled=not aps):
            neu = dict(pl)
            for a in neu["arbeitspakete"]:
                if a["id"] == ap:
                    a.setdefault("kosten", []).append({k_: v for k_, v in {"kategorie": x.get("kategorie"), "bezeichnung": x.get("bezeichnung"), "betrag_eur": x.get("betrag_eur"),
                                                                           "status": "Schätzung Kunde" if x.get("herkunft") == "Kundenangabe" else "Benchmark",
                                                                           "begruendung": (x.get("herleitung") or "") + " – Vorschlag Co-Pilot, mit dem Kunden abstimmen",
                                                                           **({"auftrag_art": "allgemein"} if x.get("kategorie") == "auftrag" else {})}.items() if v is not None})
            pj.speichere_planung(k, neu); st.rerun()
        if b2.button("", icon=":material/close:", key=f"kv_no_{i}", help="Vorschlag verwerfen"):
            p_ = pj.projekt(k); p_.setdefault("kostenvorschlaege_abgelehnt", []).append(str(x.get("bezeichnung", "")).strip().lower()); pj.speichere_projekt(k, p_); st.rerun()
    st.caption(f"Summe der offenen Vorschläge: {summe:,.0f} € · Übernehmen speichert sofort in der Planung.".replace(",", "."))
    st.divider()


ABSCHNITT_IDS = ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "B1", "B2", "B3", "B4", "C"]
BILD_TYPEN = ["png", "jpg", "jpeg", "gif", "webp", "bmp", "pdf"]


def bild_aus_upload(datei, spalte, key):
    """Bild oder PDF (z. B. Produktblatt, Präsentation des Kunden) → (Bytes, Name). Bei PDF wählt der Berater die Seite."""
    if datei is None:
        return None
    if not datei.name.lower().endswith(".pdf"):
        return datei.getvalue(), datei.name
    import pymupdf
    doc = pymupdf.open(stream=datei.getvalue(), filetype="pdf")
    seite = spalte.number_input(f"Seite im PDF (1–{doc.page_count})", 1, doc.page_count, 1, key=key)
    png = doc[seite - 1].get_pixmap(dpi=150).tobytes("png")
    spalte.image(png, caption=f"Seite {seite} – wird als Abbildung übernommen", width=260)
    return png, f"{datei.name} (Seite {seite})"


@st.cache_data(show_spinner=False, ttl=3600)
def kandidat_vorschau(bild_url, pdf_seite):
    """Vorschau einer Grafik aus einem PDF-Bericht (einmal abrufen, dann aus dem Zwischenspeicher)."""
    return pj.kandidat_bild({"bild_url": bild_url, "pdf_seite": pdf_seite})


def abbildungen_ansicht(k, p, e, alle_fragen, kandidaten):
    """Abbildungen: Teil A vom Kunden (angefragt über die Fragen), Teil B Marktgrafiken aus dem Internet (Rechte klärt der Berater)."""
    titel_von = {a["id"]: a.get("titel", a["id"]) for a in e.get("abschnitte", [])}
    abs_name = lambda i: f"{i} – {titel_von.get(i, '')}"[:70]
    firma = p["stammdaten"].get("firma", "")
    def uebernommen():
        pj.antrag_aktualisieren(k)  # Word-Antrag sofort neu bauen (ohne KI)
        st.rerun()
    st.caption("Abbildungen machen den Antrag anschaulicher. Teil A (Projektbeschreibung): Skizzen, Fotos und Messdiagramme vom Kunden – der Co-Pilot fragt sie über die Fragen an den Kunden an. "
               "Teil B (Markteinführung): Marktgrafiken, die die Nachrecherche im Internet findet – mit Quellenangabe übernehmen. Übernommene Abbildungen stehen im Antrag und in der Word-Datei unter dem Abschnitt, mit Nummer und Quelle.")

    # ---- Eingegangen mit einem Input (noch keinem Abschnitt zugeordnet) ----
    eingang = [x for x in pj.abbildungen(k) if not x.get("abschnitt")]
    if eingang:
        st.markdown(f"#### 📥 Eingegangen – noch nicht zugeordnet ({len(eingang)})")
        st.caption("Bilder, die mit einem Input vom Kunden kamen. Abschnitt und Bildunterschrift wählen – erst dann stehen sie im Antrag.")
        anfragen_offen = [q for q in alle_fragen if q.get("abbildung") and q.get("status") != "beantwortet"]
        for x in eingang:
            with st.container(border=True):
                c1, c2 = st.columns([1, 2])
                c1.image(str(pj.ordner(k) / "abbildungen" / x["datei"]), use_container_width=True)
                c2.markdown(f"**{html.escape(x.get('original', ''))}** <span class='gb-klein'>· {html.escape(x.get('eingang', ''))}</span>", unsafe_allow_html=True)
                passend = c2.selectbox("Gehört zur Anfrage (optional)", [None] + [q["id"] for q in anfragen_offen], key=f"abbz_q_{x['id']}",
                                       format_func=lambda qid: "– keine –" if qid is None else f"{qid}: {next(q['abbildung']['was'] for q in anfragen_offen if q['id'] == qid)}")
                vorschlag_abschnitt = next((q["abbildung"]["abschnitt"] for q in anfragen_offen if q["id"] == passend), "A2")
                abschnitt = c2.selectbox("Abschnitt", ABSCHNITT_IDS, index=ABSCHNITT_IDS.index(vorschlag_abschnitt) if vorschlag_abschnitt in ABSCHNITT_IDS else 1,
                                         format_func=abs_name, key=f"abbz_a_{x['id']}_{passend}")
                unterschrift = c2.text_input("Bildunterschrift", x.get("titel", ""), key=f"abbz_t_{x['id']}")
                b1, b2 = c2.columns(2)
                if b1.button("In den Antrag übernehmen", key=f"abbz_ok_{x['id']}", type="primary"):
                    pj.abbildung_aendern(k, x["id"], abschnitt=abschnitt, titel=unterschrift.strip() or x.get("titel", ""), **({"frage_id": passend} if passend else {}))
                    if passend:
                        pj.frage_status_setzen(k, passend, "beantwortet")
                    uebernommen()
                if b2.button("Verwerfen", icon=":material/delete:", key=f"abbz_d_{x['id']}"):
                    pj.abbildung_loeschen(k, x["id"]); st.rerun()

    # ---- Teil A: vom Kunden ----
    st.markdown("#### 🧑‍🔧 Teil A – vom Kunden")
    wuensche = [q for q in alle_fragen if q.get("abbildung")]
    vorhanden = {x.get("frage_id") for x in pj.abbildungen(k) if x.get("frage_id")}
    if not wuensche:
        st.info("Noch keine Abbildungs-Wünsche. Ab dem nächsten Lauf schlägt der Fachexperte passende Abbildungen vor (z. B. Systemskizze, Foto vom Versuchsaufbau, Messdiagramm) – sie erscheinen als Fragen an den Kunden.")
    for q in wuensche:
        da = q["id"] in vorhanden
        with st.container(border=True):
            st.markdown(f"<span class='gb-chip'>{q['id']}</span> <span class='gb-klein'>für {html.escape(abs_name(q['abbildung']['abschnitt']))} · "
                        f"{'✅ Bild liegt vor' if da else ('📨 beim Kunden angefragt' if q.get('status') != 'beantwortet' else 'beantwortet')}</span>"
                        f"<div style='font-weight:600;margin:4px 0'>{html.escape(q['abbildung']['was'])}</div><div class='gb-klein'>{html.escape(q.get('warum', ''))}</div>"
                        f"<div class='gb-klein' style='margin-top:4px'>Anfrage an den Kunden: „{html.escape(q['frage'])}“</div>", unsafe_allow_html=True)
            if not da:
                c1, c2 = st.columns([3, 2])
                datei = c1.file_uploader("Bild oder PDF des Kunden (z. B. Produktblatt, Präsentation)", type=BILD_TYPEN, key=f"abbu_{q['id']}")
                bild = bild_aus_upload(datei, c1, f"abbp_{q['id']}")
                unterschrift = c2.text_input("Bildunterschrift", q["abbildung"]["was"], key=f"abbt_{q['id']}")
                if bild and c2.button("In den Antrag übernehmen", key=f"abbok_{q['id']}", type="primary"):
                    pj.abbildung_hinzufuegen(k, bild[0], bild[1], q["abbildung"]["abschnitt"], unterschrift, firma, "Kunde", frage_id=q["id"])
                    pj.frage_status_setzen(k, q["id"], "beantwortet")
                    uebernommen()
    with st.expander("➕ Weitere Abbildung des Kunden hochladen (ohne Anfrage)"):
        c1, c2, c3 = st.columns([3, 2, 2])
        datei = c1.file_uploader("Bild oder PDF", type=BILD_TYPEN, key="abbu_frei")
        bild = bild_aus_upload(datei, c1, "abbp_frei")
        abschnitt = c2.selectbox("Abschnitt", ABSCHNITT_IDS, format_func=abs_name, key="abba_frei")
        unterschrift = c3.text_input("Bildunterschrift", key="abbt_frei")
        quelle = c3.text_input("Quelle", firma, key="abbq_frei")
        if bild and unterschrift.strip() and st.button("Übernehmen", key="abbok_frei"):
            pj.abbildung_hinzufuegen(k, bild[0], bild[1], abschnitt, unterschrift, quelle, "Kunde")
            uebernommen()

    # ---- Teil B: Marktgrafiken aus dem Internet ----
    st.markdown("#### 🌐 Teil B – Marktgrafiken aus dem Internet")
    schon = {x.get("kandidat_id") for x in pj.abbildungen(k) if x.get("kandidat_id")}
    funde = [kd for kd in kandidaten if kd.get("typ") == "Abbildung" and kd.get("bild_url") and kd["id"] not in schon]
    selbst = [w for w in ((e.get("nachrecherche") or {}).get("verworfen") or []) if w.get("abbildung")]
    if not funde and not selbst:
        st.info("Noch keine Funde. Der Marktanalyst benennt passende Marktgrafiken, die Nachrecherche nennt Seiten und Berichte, in denen sie stehen, "
                "und der Code holt die Grafik selbst von der Seite oder aus dem PDF.")
    if funde:
        st.caption("Vom Code geprüft: Die Grafik steht auf der genannten Seite bzw. PDF-Seite. Ob sie inhaltlich passt, entscheidest du. Die Quellenangabe wird automatisch unter die Abbildung gesetzt.")
    for kd in funde:
        with st.container(border=True):
            c1, c2 = st.columns([2, 3])
            try:
                c1.image(kandidat_vorschau(kd["bild_url"], kd.get("pdf_seite") or 0) if kd.get("pdf_seite") else kd["bild_url"], use_container_width=True)
                if kd.get("pdf_seite"):
                    c1.caption(f"Ausschnitt aus Seite {kd['pdf_seite']} des Berichts")
            except Exception:  # noqa: BLE001
                c1.caption("Vorschau nicht ladbar – Seite öffnen.")
            c2.markdown(f"**{html.escape(kd.get('titel', ''))}**  \n{html.escape(kd.get('quelle', ''))}{(' · ' + str(kd['jahr'])) if kd.get('jahr') else ''} · [Seite öffnen]({kd.get('link', '')})")
            c2.caption(f"Gesucht war: {kd.get('zu_frage', '')}")
            if kd.get("zitat_geprueft"):
                c2.caption(f"Beschriftung auf der Seite: „{kd['zitat_geprueft'][:300]}“")
            lizenz = kd.get("lizenz") or "unbekannt"
            c2.caption(f"Lizenz laut Seite: {lizenz}")
            abschnitt = c2.selectbox("Abschnitt", [i for i in ABSCHNITT_IDS if i.startswith("B")], format_func=abs_name, key=f"abba_{kd['id']}",
                                     index=max(0, [i for i in ABSCHNITT_IDS if i.startswith("B")].index(next((a for a in kd.get("abschnitte", []) if a.startswith("B")), "B1"))))
            unterschrift = c2.text_input("Bildunterschrift im Antrag", kd.get("zu_frage") or kd.get("titel", ""), key=f"abbt_{kd['id']}")
            if c2.button("In den Antrag übernehmen", key=f"abbok_{kd['id']}", type="primary"):
                try:
                    pj.abbildung_aus_internet(k, kd, abschnitt, unterschrift)
                    uebernommen()
                except Exception as ex:  # noqa: BLE001
                    c2.error(f"Bild konnte nicht geladen werden: {ex}")
    if selbst:
        with st.expander(f"Weitere Fundorte, die du selbst ansehen kannst ({len(selbst)})"):
            st.caption("Hier soll eine passende Grafik stehen, der Code konnte sie aber nicht automatisch herausholen. Seite öffnen, Bildschirmfoto oder PDF-Seite oben hochladen und die Quelle angeben.")
            for w in selbst:
                st.markdown(f"- **{html.escape(w.get('gesucht') or w.get('titel') or '')}**  \n  {html.escape(w.get('institution') or '')} · [{html.escape((w.get('titel') or w['url'])[:90])}]({w['url']})  \n"
                            f"  <span style='color:#777'>{html.escape(w.get('grund', ''))}</span>", unsafe_allow_html=True)

    # ---- Im Antrag ----
    liste = pj.abbildungen_fuer_lauf(k)
    st.markdown(f"#### 📄 Im Antrag ({len(liste)})")
    if not liste:
        st.caption("Noch keine Abbildung übernommen.")
    alle = {x["id"]: x for x in pj.abbildungen(k)}
    for nr_b, x0 in enumerate(liste, 1):
        if x0["id"] not in alle:  # automatisch erzeugt (Arbeitsplan-Grafik aus der Projektplanung)
            with st.container(border=True):
                c1, c2 = st.columns([1, 3])
                c1.image(str(pj.ordner(k) / "abbildungen" / x0["datei"]), use_container_width=True)
                c2.markdown(f"**Abbildung {nr_b}** · {html.escape(abs_name(x0['abschnitt']))} · automatisch aus der Projektplanung")
                c2.caption(f"{x0['titel']} (Quelle: {x0['quelle']}) – wird bei jeder Änderung der Planung neu gezeichnet.")
            continue
        x = alle[x0["id"]]
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])
            c1.image(str(pj.ordner(k) / "abbildungen" / x["datei"]), use_container_width=True)
            c2.markdown(f"**Abbildung {nr_b}** · {html.escape(abs_name(x['abschnitt']))} · {'vom Kunden' if x.get('herkunft') == 'Kunde' else 'aus dem Internet'}")
            t_neu = c2.text_input("Bildunterschrift", x["titel"], key=f"abbe_t_{x['id']}")
            q_neu = c2.text_input("Quelle", x.get("quelle", ""), key=f"abbe_q_{x['id']}")
            a_neu = c2.selectbox("Abschnitt", ABSCHNITT_IDS, index=ABSCHNITT_IDS.index(x["abschnitt"]) if x["abschnitt"] in ABSCHNITT_IDS else 0,
                                 format_func=abs_name, key=f"abbe_a_{x['id']}")
            b1, b2 = c2.columns(2)
            if (t_neu, q_neu, a_neu) != (x["titel"], x.get("quelle", ""), x["abschnitt"]) and b1.button("Änderung speichern", key=f"abbe_s_{x['id']}"):
                pj.abbildung_aendern(k, x["id"], titel=t_neu.strip(), quelle=q_neu.strip() or x.get("quelle", ""), abschnitt=a_neu)  # Quelle bleibt Pflicht
                uebernommen()
            if b2.button("Entfernen", icon=":material/delete:", key=f"abbe_d_{x['id']}"):
                pj.abbildung_loeschen(k, x["id"])
                uebernommen()


def gutachter_sicht(k, p, e, stand):
    """Gutachter-Sicht als Spielstand: Punkte je Kriterium (stark = 3 … fehlt = 0), Level, Einwände als Aufgabenliste zum Abhaken."""
    bew = e.get("bewertung") or []
    ff = e.get("foerderfaehigkeit") or {}
    punkte = sum(NOTE_PUNKTE.get(b.get("note"), 0) for b in bew)
    maximal = 3 * len(bew) or 1
    n_stark = sum(b.get("note") == "stark" for b in bew)
    anteil = punkte / maximal
    einw_alle = e.get("einwaende") or []
    erledigt_ = set(p.get("einwaende_erledigt") or [])
    einw_offen = sum((x.get("abschnitt_id", "") + "|" + x.get("einwand", ""))[:200] not in erledigt_ for x in einw_alle)
    # Stufen zur Exzellenz: Punkte allein reichen nicht – jede Stufe hat harte Bedingungen.
    ki_klang = sum(1 for a_ in e.get("abschnitte", []) for x in a_.get("aussagen", [])
                   if not x.get("gesperrt") and any("Klingt nach KI-Text" in h for h in x.get("hinweise") or []))
    fassung = f"{(pj.laeufe(k) or [0])[-1]}|{e.get('planung_aktualisiert', '')}"  # jede neue Fassung braucht ein neues Urteil
    urteil = p.get("berater_urteil") or {}
    urteil_gilt = urteil.get("fassung") == fassung
    berater_ok = urteil_gilt and urteil.get("exzellent")
    # Merkmale des Antrags selbst – nicht der Arbeitsschritte dorthin
    stufen = [
        ("Förderfähigkeit klar", ff.get("einschaetzung") == "voraussichtlich förderfähig", ff.get("einschaetzung", "–")),
        ("Keine offenen Stellen im Text", stand["offene_stellen"] == 0, f"{stand['offene_stellen']} offen"),
        ("Alle Einwände des Gutachters bearbeitet", einw_offen == 0, f"{einw_offen} offen"),
        ("Alle 7 Kriterien „stark“", bool(bew) and n_stark == len(bew), f"{n_stark} von {len(bew)}"),
        ("Klingt nicht nach KI", ki_klang == 0, "keine KI-Muster mehr" if ki_klang == 0 else f"{ki_klang} Sätze mit KI-Muster"),
        ("Urteil des Beraters: exzellent", bool(berater_ok),
         ("von dir bestätigt" if berater_ok else "du hältst ihn noch nicht für exzellent") if urteil_gilt else
         ("dein Urteil galt einer älteren Fassung" if urteil else "dein Urteil steht noch aus")),
    ]
    erfuellt = sum(ok for _, ok, _ in stufen)
    if ff.get("einschaetzung") == "kritisch":
        level = ("⛔ Kritisch", "Förderfähigkeit zuerst klären – sonst lohnt kein Feinschliff")
    elif erfuellt == len(stufen):
        level = ("🏆 Exzellent", "Einreichungsreif auf höchstem Niveau")
    elif stufen[0][1] and stufen[1][1] and anteil >= 0.8:
        level = ("🥇 Würde durchgehen", "Solide förderfähig – für Exzellenz fehlt noch der Feinschliff")
    elif anteil >= 0.6:
        level = ("🥈 Gute Grundlage", "Der Text trägt – aber es fehlen noch wichtige Angaben")
    else:
        level = ("🥉 Rohfassung", "Wichtige Angaben fehlen noch")
    # Verlauf über alle Stände (für Veränderung, Erfolge und die Zeitleiste)
    verlauf_kz = []
    for nr_ in pj.laeufe(k):
        e_ = e if nr_ == (pj.laeufe(k) or [0])[-1] else pj.ergebnis(k, nr_)
        if e_:
            verlauf_kz.append(stand_kennzahlen(k, p, e_))
    jetzt = verlauf_kz[-1] if verlauf_kz else stand_kennzahlen(k, p, e)
    vorher = verlauf_kz[-2] if len(verlauf_kz) >= 2 else None
    veraendert = (f'<div style="font-size:.9rem;font-weight:700;color:{"#0f766e" if punkte >= vorher["punkte"] else "#b91c1c"}">'
                  f'{"▲ +" if punkte > vorher["punkte"] else ("▼ " if punkte < vorher["punkte"] else "＝ ")}{punkte - vorher["punkte"] if punkte != vorher["punkte"] else ""}'
                  f' seit Stand {vorher["nr"]}</div>') if vorher else ""
    # Einreichungsreife: Arbeitsschritte und Formales – ohne sie kein Einreichen, unabhängig von der Textqualität
    pl = pj.planung(k) or {}
    pflicht = [
        ("Projekt-Steckbrief bestätigt", bool((pj.steckbrief(k) or {}).get("bestaetigt")), "im Reiter Projekt-Steckbrief"),
        ("Förderfähigkeit: voraussichtlich förderfähig", ff.get("einschaetzung") == "voraussichtlich förderfähig", ff.get("einschaetzung", "–")),
        ("Keine offenen Stellen im Text", stand["offene_stellen"] == 0, f"{stand['offene_stellen']} offen"),
        ("Alle Fragen an den Kunden geklärt", stand.get("fragen", 0) == 0, f"{stand.get('fragen', 0)} offen"),
        ("Alle Vorschläge mit dem Kunden abgestimmt", stand.get("vorschlaege", (0, 0))[0] >= stand.get("vorschlaege", (0, 0))[1], "{} von {}".format(*stand.get("vorschlaege", (0, 0)))),
        ("Alle Quellen geprüft", stand.get("quellen", (0, 0))[0] >= stand.get("quellen", (0, 0))[1], "{} von {}".format(*stand.get("quellen", (0, 0)))),
        ("Alle Prüfhinweise erledigt", stand.get("hinweise", (0, 0))[0] >= stand.get("hinweise", (0, 0))[1], "{} von {}".format(*stand.get("hinweise", (0, 0)))),
        ("Projektplanung vollständig", bool(pl.get("personal") and pl.get("arbeitspakete") and any(a.get("kosten") for a in pl.get("arbeitspakete", []))),
         "Fördersatz, Arbeitsplan, Personal, Sach- und Fremdkosten" if not pl else
         ", ".join([t for t, ok in (("Personal fehlt", pl.get("personal")), ("Arbeitspakete fehlen", pl.get("arbeitspakete")),
                                    ("Sach- und Fremdkosten fehlen", any(a.get("kosten") for a in pl.get("arbeitspakete", [])))) if not ok]) or "alles erfasst"),
        (f"Umfang rund {SEITEN_ZIEL} Seiten", jetzt["seiten"] >= SEITEN_ZIEL - 2, f"≈ {jetzt['seiten']} Seiten"),
    ]
    einreichbar = all(ok for _, ok, _ in pflicht)
    bg, fg_, sym = FF_STIL.get(ff.get("einschaetzung"), ("#f1f5f9", "#334155", "❔"))
    kopf_l, kopf_r = st.columns([2, 3], gap="medium")
    kopf_l.markdown(f"""<div class="gb-karte" style="text-align:center">
<div class="gb-klein">Kriterien-Punkte des Gutachter-Assistenten</div>
<div style="font-size:2.6rem;font-weight:800;color:#0f766e;line-height:1.1">{punkte}<span style="font-size:1.2rem;color:#94a3b8"> / {maximal}</span></div>{veraendert}
<div style="background:#e2e8f0;border-radius:99px;height:10px;margin:8px 0"><div style="width:{anteil * 100:.0f}%;background:linear-gradient(90deg,#14b8a6,#0f766e);height:10px;border-radius:99px"></div></div>
<div style="font-size:1.15rem;font-weight:700">{level[0]}</div><div class="gb-klein">{level[1]}</div></div>""", unsafe_allow_html=True)
    kopf_r.markdown(f"""<div class="gb-karte" style="background:{bg};border-color:{fg_}33">
<div class="gb-klein">Förderfähigkeit – Einschätzung des Gutachter-Assistenten</div>
<div style="font-size:1.2rem;font-weight:700;color:{fg_};margin:2px 0 6px 0">{sym} {html.escape(ff.get("einschaetzung", "–"))}</div>
<div style="line-height:1.5">{html.escape(ff.get("begruendung", ""))}</div></div>""", unsafe_allow_html=True)

    # ---- Einreichung: wann ist der Antrag fertig? ----
    n_ok = sum(ok for _, ok, _ in pflicht)
    st.markdown(f"#### 📨 Bereit zur Einreichung? · {n_ok} von {len(pflicht)}")
    if einreichbar:
        st.success("✅ **Einreichbar.** Alle Pflichtpunkte sind erfüllt. Ob der Antrag zusätzlich exzellent ist, zeigt der Weg zur Exzellenz darunter.")
    else:
        st.caption("Pflichtpunkte, bevor der Antrag eingereicht werden kann: Inhalt, Abstimmung mit dem Kunden, Formales und Umfang. Exzellenz ist das Ziel darüber hinaus.")
    seiten_anteil = min(1.0, jetzt["seiten"] / SEITEN_ZIEL)
    st.markdown(f"""<div class="gb-karte" style="margin-bottom:10px;padding:10px 14px"><div style="display:flex;justify-content:space-between"><b>📏 Umfang</b>
<span class="gb-klein">≈ {jetzt['seiten']} von rund {SEITEN_ZIEL} Seiten · {jetzt['woerter']:,} Wörter{' · ohne Planungstabellen (Projektplanung fehlt)' if not pl else ''}</span></div>
<div style="background:#e2e8f0;border-radius:99px;height:10px;margin-top:6px"><div style="width:{seiten_anteil * 100:.0f}%;background:{'#0f766e' if jetzt['seiten'] >= SEITEN_ZIEL - 2 else '#ca8a04'};height:10px;border-radius:99px"></div></div></div>""".replace(",", "."),
                unsafe_allow_html=True)
    ez = st.columns(3, gap="small")
    for i, (name, ok, wert) in enumerate(pflicht):
        ez[i % 3].markdown(f"""<div class="gb-karte" style="margin-bottom:8px;padding:9px 12px;{'background:#ecfdf5;border-color:#99d8cd' if ok else ''}">
<div style="font-weight:600;font-size:.95rem">{'✅' if ok else '⬜'} {html.escape(name)}</div><div class="gb-klein">{html.escape(str(wert))}</div></div>""", unsafe_allow_html=True)

    st.markdown(f"#### Weg zur Exzellenz · {erfuellt} von {len(stufen)} Stufen")
    st.caption("Merkmale eines exzellenten Antrags. Fünf misst die App, das sechste ist dein Urteil – deine Erfahrung entscheidet, ob der Antrag wirklich überzeugt. Exzellent ist er erst, wenn alle sechs erfüllt sind.")
    pz = st.columns(3, gap="small")
    for i, (name, ok, wert) in enumerate(stufen):
        pz[i % 3].markdown(f"""<div class="gb-karte" style="margin-bottom:8px;padding:10px 12px;{'background:#ecfdf5;border-color:#99d8cd' if ok else ''}">
<div style="font-weight:600">{'✅' if ok else '⬜'} {html.escape(name)}</div><div class="gb-klein">{html.escape(str(wert))}</div></div>""", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("**🧑‍💼 Dein Urteil als Berater**")
        st.caption("Würdest du diese Fassung so einreichen? Die KI bewertet nur, was im Text steht – ob der Antrag den Gutachter wirklich überzeugt, beurteilst du. "
                   "**Wirkung:** „Exzellent“ ist die sechste Stufe – ohne sie gibt es kein 🏆. Deine Notiz geht beim nächsten Lauf als Arbeitsauftrag an den Lektor "
                   "(z. B. „Innovation in A7 schärfer gegen Hersteller-Heizkurven abgrenzen“). Beides gilt nur für die aktuelle Fassung.")
        wahl = st.radio("Urteil", ["Noch nicht exzellent", "Exzellent – so würde ich einreichen"], horizontal=True, label_visibility="collapsed",
                        index=1 if berater_ok else 0, key=f"bu_{k}_{fassung}")
        notiz = st.text_area("Was fehlt noch? – geht beim nächsten Lauf als Arbeitsauftrag an den Lektor", urteil.get("notiz", "") if urteil_gilt else "", height=80, key=f"bun_{k}_{fassung}",
                             placeholder="z. B. A1 zu lang, Marktbedarf früher bringen; A7: Abgrenzung zu adaptiven Heizkurven mit den Feldtest-Werten belegen")
        if (wahl.startswith("Exzellent") != bool(berater_ok)) or (notiz != (urteil.get("notiz", "") if urteil_gilt else "")):
            if st.button("Urteil speichern", key=f"bus_{k}"):
                p["berater_urteil"] = {"fassung": fassung, "exzellent": wahl.startswith("Exzellent"), "notiz": notiz.strip(),
                                       "am": dt.datetime.now().isoformat(timespec="minutes")}
                pj.speichere_projekt(k, p); st.rerun()
        elif urteil_gilt:
            st.caption(f"Gespeichert am {urteil.get('am', '').replace('T', ' um ')}." + (" Die Notiz geht beim nächsten Lauf an den Lektor." if urteil.get("notiz") else ""))

    # ---- Erfolge ----
    abz = erfolge(verlauf_kz or [jetzt], einreichbar, erfuellt == len(stufen))
    st.markdown(f"#### 🏅 Erfolge · {sum(a[3] for a in abz)} von {len(abz)}")
    st.markdown('<div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:6px">' + "".join(
        f'<div title="{html.escape(beschr)}" style="border:1px solid {"#99d8cd" if an else "#e2e8f0"};background:{"#ecfdf5" if an else "#f8fafc"};'
        f'border-radius:12px;padding:8px 12px;min-width:150px;{"" if an else "filter:grayscale(1);opacity:.55"}">'
        f'<div style="font-size:1.4rem;line-height:1">{sym_}</div><div style="font-weight:700;font-size:.9rem;margin-top:4px">{html.escape(name)}</div>'
        f'<div class="gb-klein" style="font-size:.75rem">{html.escape(beschr) if an else "🔒 " + html.escape(beschr)}</div></div>'
        for sym_, name, beschr, an in abz) + "</div>", unsafe_allow_html=True)

    # ---- Verlauf ----
    st.markdown("#### 📈 Verlauf")
    st.caption("Nach jeder Aktualisierung mit neuem Input: Gutachter-Punkte und Wortzahl, mit Veränderung zum Stand davor.")
    verlauf_ansicht(verlauf_kz or [jetzt])

    st.markdown("#### Kriterien")
    st.caption("So bewertet der Gutachter-Assistent den aktuellen Stand. Je Kriterium bis zu 3 Punkte: stark ●●● · ausreichend ●●○ · schwach ●○○ · fehlt ○○○.")
    spalten = st.columns(2, gap="medium")
    reihenfolge = sorted(bew, key=lambda b: NOTE_PUNKTE.get(b.get("note"), 0))  # Baustellen zuerst
    for i, b in enumerate(reihenfolge):
        note = b.get("note", "fehlt"); n = NOTE_PUNKTE.get(note, 0); farbe = NOTE_FARBE.get(note, "#64748b")
        punkte_html = "".join(f'<span style="display:inline-block;width:26px;height:8px;border-radius:4px;margin-right:3px;background:{farbe if j < n else "#e2e8f0"}"></span>' for j in range(3))
        ziel = "✓ Ziel erreicht" if note == "stark" else f"noch {3 - n} Punkt{'e' if 3 - n > 1 else ''} bis „stark“"
        alt_note = (vorher or {}).get("noten", {}).get(b.get("kriterium"))
        if alt_note and alt_note != note:
            besser = n > NOTE_PUNKTE.get(alt_note, 0)
            ziel += f' · <span style="color:{"#0f766e" if besser else "#b91c1c"};font-weight:700">{"▲" if besser else "▼"} vorher „{html.escape(alt_note)}“</span>'
        spalten[i % 2].markdown(f"""<div class="gb-karte" style="margin-bottom:12px;border-left:5px solid {farbe}">
<div style="display:flex;justify-content:space-between;align-items:center"><div style="font-weight:700">{KRIT_ICON.get(b.get("kriterium"), "•")} {html.escape(b.get("kriterium", ""))}</div>
<div style="font-weight:700;color:{farbe}">{html.escape(note)}</div></div>
<div style="margin:6px 0 2px 0">{punkte_html} <span class="gb-klein">{ziel}</span></div>
<div style="line-height:1.5;margin-top:6px">{html.escape(b.get("begruendung", ""))}</div></div>""", unsafe_allow_html=True)

    einw = e.get("einwaende") or []
    if einw:
        st.markdown("#### Einwände – Aufgabenliste")
        erledigt = set(p.get("einwaende_erledigt") or [])
        schl = lambda x: (x.get("abschnitt_id", "") + "|" + x.get("einwand", ""))[:200]
        fertig = sum(schl(x) in erledigt for x in einw)
        st.progress(fertig / len(einw), text=f"{fertig} von {len(einw)} Einwänden bearbeitet")
        st.caption("Abhaken, was du im Antrag (✏️ Bearbeiten) oder mit dem Kunden geklärt hast. Die Noten oben ändern sich erst mit dem nächsten Lauf – dann prüft der Gutachter-Assistent neu.")
        neu_erledigt = set(erledigt)
        for i, x in enumerate(einw):
            c_box, c_txt = st.columns([1, 20])
            an = c_box.checkbox("erledigt", value=schl(x) in erledigt, key=f"ew_{k}_{i}", label_visibility="collapsed")
            (neu_erledigt.add if an else neu_erledigt.discard)(schl(x))
            stil = "opacity:.5;text-decoration:line-through" if an else ""
            stelle = x.get("textstelle") or ""
            c_txt.markdown(f"""<div style="{stil}"><span class="gb-chip">{html.escape(x.get("abschnitt_id", ""))}</span> <span class="gb-klein">{html.escape(x.get("kategorie", ""))}</span>
<div style="font-weight:600;margin:3px 0">{html.escape(x.get("einwand", ""))}</div>
<div style="color:#0f766e">→ {html.escape(x.get("verbesserung", ""))}</div>
{f'<details class="gb-beleg"><summary><span class="gb-mehr" style="margin:0">Textstelle im Antrag zeigen</span></summary><div class="gb-beleg-voll">{html.escape(stelle)}</div></details>' if stelle else ""}</div>""",
                           unsafe_allow_html=True)
        if neu_erledigt != erledigt:
            p["einwaende_erledigt"] = sorted(neu_erledigt); pj.speichere_projekt(k, p); st.rerun()
        if einw and fertig == len(einw):
            st.success("🎉 Alle Einwände bearbeitet – Zeit für „Antrag aktualisieren“, dann bewertet der Gutachter-Assistent neu.")


def steckbrief_ansicht(punkte, dokumente):
    """Lesbare Darstellung: nach Art gruppiert, voller Text, Beleg mit verständlichem Namen und Zitat."""
    gruppen = {}
    for x in punkte:
        gruppen.setdefault(x.get("art") or "Sonstiges", []).append(x)
    reihen = [a for a in SB_ARTEN if a in gruppen] + [a for a in gruppen if a not in SB_ARTEN]
    spalten = st.columns(2, gap="medium")
    for n, art in enumerate(reihen):
        icon, titel = SB_KOPF.get(art, ("•", art))
        zeilen = ""
        for x in gruppen[art]:
            quelle, zitat = beleg_lesbar(x.get("beleg"), dokumente)
            zeilen += (f'<div style="margin:8px 0 10px 0"><div style="font-size:.98rem;line-height:1.45">{html.escape(x.get("inhalt") or "")}</div>'
                       + beleg_html(quelle, zitat if zitat != (x.get("inhalt") or "").strip() else "") + "</div>")
        spalten[n % 2].markdown(f'<div class="gb-karte" style="margin-bottom:12px"><div style="font-weight:700;color:#0f766e;margin-bottom:2px">{icon} {titel}</div>{zeilen}</div>',
                                unsafe_allow_html=True)


def abschnitt_punkte(a, kandidaten, offene_fragen):
    """Alles, was der Berater in einem Abschnitt prüfen/entscheiden muss – in Reihenfolge des Textes, nummeriert."""
    text = a.get("antragstext", "") or ""
    punkte = []
    for x in a.get("aussagen", []):
        s = x.get("satz", "")
        if not s or x.get("gesperrt") or s not in text:
            continue
        if x.get("herkunft") == "Zur Bestätigung":
            punkte.append({"typ": "vorschlag", "satz": s, "x": x})
        elif x.get("herkunft") == "Quelle":
            punkte.append({"typ": "quelle", "satz": s, "x": x, "kd": kandidat_fuer(x.get("zitat"), kandidaten)})
        for teil in x.get("praezisierungen") or []:   # nur dieser Teil des belegten Satzes stammt von der KI
            punkte.append({"typ": "vorschlag", "satz": s, "teil": teil, "x": x})
        if x.get("hinweise"):
            punkte.append({"typ": "hinweis", "satz": s, "x": x})
    punkte.sort(key=lambda p: (text.find(p["satz"]), p["satz"].find(p["teil"]) if p.get("teil") else -1))
    for i, p in enumerate(punkte):
        p["nr"] = i + 1
    fragen = [q for q in offene_fragen if a["id"] in (q.get("abschnitte") or [])]
    return punkte, fragen


def antrag_html(a, punkte):
    t = a.get("antragstext", "") or ""
    belegt = {x["satz"]: x for x in a.get("aussagen", []) if x.get("herkunft") == "Kundenangabe" and x.get("zitat") and not x.get("gesperrt")}
    berater = {x["satz"] for x in a.get("aussagen", []) if x.get("herkunft") == "Berater"}
    nach_satz = {}
    for p in punkte:
        nach_satz.setdefault(p["satz"], []).append(p)
    alle = list(dict.fromkeys([p["satz"] for p in punkte] + list(belegt) + list(berater)))
    platz = {}
    for n, s in enumerate(alle):
        if s not in t:
            continue
        ps = nach_satz.get(s, [])
        teile = [p["teil"] for p in ps if p.get("teil")]
        ganz = [p for p in ps if not p.get("teil")]
        kl = (["best"] if any(p["typ"] == "vorschlag" for p in ganz) else []) + (["pruef"] if any(p["typ"] == "hinweis" for p in ps) else []) \
            + (["quelle"] if any(p["typ"] == "quelle" for p in ps) else []) + (["beleg"] if s in belegt and not ganz else []) + (["berater"] if s in berater else [])
        tip = f"Beleg aus {belegt[s].get('quelle_name') or 'den Unterlagen'}: „{belegt[s].get('zitat', '')[:200]}“" if s in belegt else ("Vom Berater formuliert" if s in berater else "")
        marken = "".join(f'<sup class="nr nr-{p["typ"]}">{p["nr"]}</sup>' for p in ps)
        t = t.replace(s, f"\x01{n}\x02", 1)
        innen = html.escape(s)
        for tl in teile:   # nur der präzisierte Teil türkis
            innen = innen.replace(html.escape(tl), f'<span class="best">{html.escape(tl)}</span>', 1)
        platz[n] = f'<span class="{" ".join(kl)}" title="{html.escape(tip)}">{innen}</span>{marken}'
    h = html.escape(t)
    h = re.sub(r"\[OFFEN[^\]]*\]", lambda m: f'<span class="offen">{m.group(0)}</span>', h)
    h = re.sub("\x01(\\d+)\x02", lambda m: platz[int(m.group(1))], h)
    return f'<div class="gb-text" lang="de">{absaetze_html(h)}</div>'


def absaetze_html(h):
    """Text mit Zeilenumbrüchen → Absätze (<p>) und Aufzählungen (<ul>) – wie in der Word-Datei."""
    out, liste = [], False
    for z in h.split("\n"):
        if not z.strip():
            continue
        m = re.match(r"^((?:<span[^>]*>)*)\s*[-•]\s+", z)
        if m:
            if not liste:
                out.append("<ul>"); liste = True
            out.append(f"<li>{m.group(1)}{z[m.end():]}</li>")
        else:
            if liste:
                out.append("</ul>"); liste = False
            z = re.sub(r"^((?:<span[^>]*>)*)(AP\s?\d+\s*(?:[–-][^:<]{3,140}?)?:)", r'\1<strong class="ap">\2</strong>', z)  # Arbeitspaket-Titel fett
            out.append(f"<p>{z}</p>")
    return "".join(out) + ("</ul>" if liste else "")


def seite_ergebnis():
    k = projekt_waehlen()
    if not k:
        st.info("Bitte zuerst ein Projekt anlegen."); return
    e, p = pj.ergebnis(k), pj.projekt(k)
    if not e:
        kopf(p["stammdaten"].get("firma", k), "Noch kein Ergebnis"); st.page_link(SEITEN["treffen"], label="→ Ersten Input vom Kunden erfassen", icon="📥"); return
    pm = e.get("projektmanagement", {})
    sym, txt, _, _ = pj.ampel(k)
    kopf(f"{p['stammdaten'].get('firma', k)} – Antrag, Stand {pm.get('runde', len(pj.laeufe(k)))}", f"{sym} {txt} · Stand {pm.get('datum', '')}")
    if e.get("planung_aktualisiert"):
        st.caption(f"🔄 Zuletzt aktualisiert am {e['planung_aktualisiert'].replace('T', ' um ')} (Projektplanung bzw. Fassung des Beraters übernommen – ohne neuen Gesamtlauf).")
    ent = pj.entscheidungen(k)
    abschn = e.get("abschnitte", [])
    kandidaten = (pj.akte(k) or {}).get("kandidaten", [])
    alle_fragen = pj.fragen_aktuell(k, e)
    offene = [q for q in alle_fragen if q.get("status") in ("offen", "beim Kunden")] if alle_fragen else pm.get("offene_fragen", [])
    je = {a["id"]: abschnitt_punkte(a, kandidaten, offene) for a in abschn}
    alle_p = [p_ for a in abschn for p_ in je[a["id"]][0]]

    # ---- Weg zur Einreichung (was noch zu tun ist) ----
    vor = [x for x in alle_p if x["typ"] == "vorschlag"]; hin = [x for x in alle_p if x["typ"] == "hinweis"]
    qu = {x["kd"]["id"]: x["kd"] for x in alle_p if x["typ"] == "quelle" and x.get("kd")}
    v_ok = sum(1 for x in vor if ent["vorschlaege"].get(pj.schluessel(x["satz"] + (x.get("teil") or "")), {}).get("status", "offen") != "offen")
    h_ok = sum(1 for x in hin if ent["hinweise"].get(pj.schluessel(x["satz"])))
    q_ok = sum(1 for kid, kd in qu.items() if kd.get("status") == "freigegeben" or ent["quellen"].get(kid))
    woerter = sum(len(re.sub(r"\[OFFEN[^\]]*\]", " ", a.get("antragstext", "")).split()) for a in abschn)
    m = st.columns(5)
    m[0].metric("Antrag (Wörter)", f"{woerter:,}".replace(",", "."))
    m[1].metric("Vorschläge geklärt", f"{v_ok} / {len(vor)}", help="Türkis markierte Vorschläge des Co-Piloten – mit dem Kunden bestätigen, ändern oder ablehnen")
    m[2].metric("Quellen geprüft", f"{q_ok} / {len(qu)}", help="Im Antrag zitierte Literatur/Webquellen – vor der Einreichung kurz gegenlesen und freigeben")
    m[3].metric("Prüfhinweise erledigt", f"{h_ok} / {len(hin)}", help="Sätze, bei denen der Prüfcode etwas angemerkt hat – sie stehen im Antrag, bitte kurz ansehen")
    m[4].metric("Fragen an den Kunden", len(offene), help="Informationen, die nur der Kunde liefern kann – per E-Mail, Telefon oder im nächsten Treffen")
    with st.expander("ℹ️ Wie lese ich diese Seite?"):
        st.markdown("""Links steht der **Antrag**, Abschnitt für Abschnitt. Rechts daneben steht alles, was **Sie** in diesem Abschnitt tun müssen – mit Nummern, die im Text wieder auftauchen.

- <span style="background:#ccf3f3">&nbsp;Türkis&nbsp;</span> = **Vorschlag** des Co-Piloten (z. B. Prüfmethode, Vorgehen). Er steht im Antrag, muss aber vom Kunden bestätigt werden.
- <span style="border-bottom:2px solid #2563eb">Blau unterstrichen</span> = stützt sich auf eine **Quelle** (z. B. Studie eines Beratungshauses, Verbands, Instituts oder einer Behörde). Rechts sehen Sie die zitierte Stelle und den Link – kurz prüfen, dann freigeben.
- <span style="text-decoration:underline wavy #d97706">Orange gewellt</span> = **Prüfhinweis** des Prüfcodes. Der Satz bleibt stehen; bitte ansehen.
- <span style="background:#fff1a8">&nbsp;[OFFEN]&nbsp;</span> = Information, die nur der Kunde liefern kann → steht als Frage in der Fragenliste.
- <span style="border-bottom:1px dotted #0f766e">Fein unterstrichen</span> = belegt durch Unterlagen des Kunden (Mauszeiger zeigt, aus welcher Unterlage der Beleg stammt).
- <span style="border-bottom:2px solid #7c3aed;background:rgba(124,58,237,.06)">Violett unterstrichen</span> = **vom Berater** selbst formuliert oder geändert.
- Ohne Markierung = **Formulierung der KI** (Fachwissen, Einordnung, Argumentation) – fachlich prüfen.

Ihre Entscheidungen werden sofort gespeichert und beim **nächsten Aktualisieren** automatisch übernommen.""", unsafe_allow_html=True)

    sb = pj.steckbrief(k)
    if not (sb or {}).get("bestaetigt"):
        st.warning("**Projekt-Steckbrief noch nicht bestätigt.** Er legt fest, was genau das Projekt ist – der Co-Pilot darf es erklären, aber nicht verändern. Bitte im Reiter „Projekt-Steckbrief“ mit dem Kunden durchgehen und bestätigen.")
    t = st.tabs(["📄 Antrag prüfen", "🧭 Projekt-Steckbrief", f"❓ Fragen an den Kunden ({len(offene)})", "📋 Projektmanagement", "⚖ Gutachter-Sicht", f"🖼 Abbildungen ({sum(1 for x_ in pj.abbildungen(k) if x_.get('abschnitt'))}" + (f" · {sum(1 for x_ in pj.abbildungen(k) if not x_.get('abschnitt'))} neu" if any(not x_.get("abschnitt") for x_ in pj.abbildungen(k)) else "") + ")", "⬇ Dateien", "🕓 Verlauf"])
    with t[0]:
        teile = {"A": "Teil A – Projektbeschreibung", "B": "Teil B – Markteinführungskonzept", "C": "Teil C – Arbeitsplan"}
        zaehl = {tl: sum(len(je[a["id"]][0]) for a in abschn if a["teil"] == tl) for tl in teile}
        wahl = st.radio("Teil", list(teile), horizontal=True, key="teil", label_visibility="collapsed",
                        format_func=lambda tl: teile[tl] + (f"  ·  {zaehl[tl]} zu tun" if zaehl[tl] else "  ·  ✓"))
        abs_t = [a for a in abschn if a["teil"] == wahl]
        nr, punkte_t = 0, []
        for a in abs_t:
            for pt in je[a["id"]][0]:
                nr += 1; pt["nr"] = nr; pt["abschnitt"] = a["id"]; punkte_t.append(pt)
        fragen_t = list({q["id"]: q for a in abs_t for q in je[a["id"]][1]}.values())
        if st.session_state.get("_text_meldung"):
            st.success(st.session_state.pop("_text_meldung"))
        bt = pj.berater_texte(k)
        if st.session_state.pop("_bearbeiten_aus", None) == wahl:
            st.session_state["bearbeiten_" + wahl] = False
        bearbeiten = st.toggle("✏️ Text bearbeiten", key="bearbeiten_" + wahl, help="Abschnitte selbst umformulieren, ergänzen oder kürzen. Nach dem Speichern sind Antrag und Word-Dateien sofort auf diesem Stand.")
        links, rechts = st.columns([3, 2], gap="large")
        if bearbeiten:
            with links:
                st.caption("Quellennummern [n] setzt der Code nach dem Speichern neu. Markierungen wie [OFFEN: …] können stehen bleiben oder ersetzt werden.")
                neu_t = {}
                for a in abs_t:
                    t0 = a.get("antragstext", "")
                    neu_t[a["id"]] = st.text_area(a["titel"], t0, height=min(620, 90 + len(t0) // 4), key=f"txt_{wahl}_{a['id']}")
                c1, c2 = st.columns(2)
                if c1.button("💾 Änderungen speichern", type="primary", key="txt_speichern"):
                    jetzt = __import__("datetime").datetime.now().isoformat(timespec="minutes")
                    geaendert = [a["id"] for a in abs_t if neu_t[a["id"]].strip() != (a.get("antragstext", "") or "").strip()]
                    for aid in geaendert:
                        bt[aid] = {"text": neu_t[aid].strip(), "am": jetzt, "art": "Berater"}
                    if geaendert:
                        pj.speichere_berater_texte(k, bt)
                        with st.spinner("Antrag und Word-Dateien werden aktualisiert …"):
                            pj.antrag_aktualisieren(k)
                        st.session_state["_text_meldung"] = f"Gespeichert: {', '.join(geaendert)}. Antrag, Prüfungen und Word-Dateien sind auf diesem Stand; beim nächsten Treffen übernimmt der Co-Pilot Ihre Fassung."
                    st.session_state["_bearbeiten_aus"] = wahl
                    st.rerun()
                if c2.button("Abbrechen", key="txt_abbrechen"):
                    st.session_state["_bearbeiten_aus"] = wahl; st.rerun()
            with rechts:
                st.markdown("#### Bearbeitete Abschnitte")
                eigene = [a for a in abs_t if a["id"] in bt]
                if not eigene:
                    st.caption("Noch keine eigenen Fassungen in diesem Teil.")
                for a in eigene:
                    with st.container(border=True):
                        st.markdown(f"**{a['titel']}**<br><span class='gb-klein'>{html.escape(bt[a['id']].get('art', ''))} · {html.escape(bt[a['id']].get('am', '').replace('T', ' '))}</span>", unsafe_allow_html=True)
                        if st.button("↩ KI-Fassung wiederherstellen", key="reset_" + a["id"]):
                            bt.pop(a["id"], None); pj.speichere_berater_texte(k, bt)
                            with st.spinner("Antrag wird aktualisiert …"):
                                pj.antrag_aktualisieren(k)
                            st.session_state["_text_meldung"] = f"{a['id']}: KI-Fassung wiederhergestellt."; st.rerun()
        if not bearbeiten:
          with links:
              with st.container(height=780, border=False):
                  if wahl == "C" and pj.planung(k):
                      g = grafik.gantt(pj.planung(k))
                      if g is not None:
                          st.markdown("##### Zeitplan der Arbeitspakete")
                          st.altair_chart(g, use_container_width=True)
                  elif wahl == "C":
                      st.info("Zeitplan und Tabelle „Personaleinsatz je Arbeitspaket und Qualifikation“ erscheinen hier und in der Word-Datei, sobald die Projektplanung angelegt ist – "
                              "auf der Seite Projektplanung den Arbeitsplan aus dem Antragsentwurf übernehmen bzw. eintragen.")
                      st.page_link(SEITEN["planung"], label="→ Zur Projektplanung", icon="📊")
                  abb_nummern = {}
                  for nr_b, x_b in enumerate(pj.abbildungen_fuer_lauf(k), 1):
                      abb_nummern.setdefault(x_b["abschnitt"], []).append((nr_b, x_b))
                  for a in abs_t:
                      w = len(re.sub(r"\[OFFEN[^\]]*\]", " ", a.get("antragstext", "")).split())
                      vb = a.get("vom_berater")
                      marke = (f"  <span class='gb-art'>{'🔄 an Planung angepasst' if 'Planung' in (vb.get('art') or '') else '✏️ vom Berater bearbeitet'}</span>" if vb else "")
                      st.markdown(f"##### {a['titel']}  <span class='gb-klein'>· {w} Wörter</span>{marke}", unsafe_allow_html=True)
                      st.markdown(antrag_html(a, je[a["id"]][0]), unsafe_allow_html=True)
                      for nr_b, x_b in [z for z in abb_nummern.get(a["id"], []) if z[1].get("id") != "personal"]:
                          st.image(str(pj.ordner(k) / "abbildungen" / x_b["datei"]), width=520,
                                   caption=f"Abbildung {nr_b}: {x_b['titel']}" + (f" (Quelle: {x_b['quelle']})" if x_b.get("quelle") else ""))
                  if wahl == "C" and pj.planung(k):  # Unterabschnitt Personalplanung (wie in der Word-Datei)
                      personalplanung_ansicht(pj.planung(k), next(((n_, x_) for n_, x_ in abb_nummern.get("C", []) if x_.get("id") == "personal"), None), k)
          with rechts:
              with st.container(height=780, border=False):
                  st.markdown(f"#### Zu tun in {teile[wahl].split(' – ')[0]}")
                  if not punkte_t and not fragen_t:
                      st.success("Nichts zu tun – dieser Teil ist belegt.")
                  for pt in punkte_t:
                      h = pj.schluessel(pt["satz"] + (pt.get("teil") or "") if pt["typ"] == "vorschlag" else pt["satz"])
                      kurz = " ".join(pt["satz"].split()[:16]) + (" …" if len(pt["satz"].split()) > 16 else "")
                      with st.container(border=True):
                          if pt["typ"] == "vorschlag":
                              x_ = pt["x"]
                              if pt.get("teil"):
                                  st.markdown(f"<span class='nr nr-vorschlag'>{pt['nr']}</span> **Präzisierung der KI – mit dem Kunden klären** <span class='gb-klein'>({pt['abschnitt']})</span>"
                                              f"<br>„<span style='background:#ccf3f3'>{html.escape(pt['teil'])}</span>“"
                                              f"<br><span class='gb-klein'>Der Kunde sagte: „{html.escape(str(x_.get('zitat', ''))[:200])}“ ({html.escape(x_.get('quelle_name') or '')})</span>", unsafe_allow_html=True)
                              else:
                                  st.markdown(f"<span class='nr nr-vorschlag'>{pt['nr']}</span> **Vorschlag – mit dem Kunden klären** <span class='gb-klein'>({pt['abschnitt']})</span><br><span class='gb-klein'>„{html.escape(kurz)}“</span>"
                                              + (f"<br><span class='gb-klein'>Bisher vom Kunden: „{html.escape(str(x_.get('zitat'))[:200])}“</span>" if x_.get("zitat") else ""), unsafe_allow_html=True)
                              alt = ent["vorschlaege"].get(h, {})
                              opt = ["offen", "bestätigt", "geändert", "abgelehnt"]
                              wahl_v = st.radio("Entscheidung", opt, index=opt.index(alt.get("status", "offen")), horizontal=True, key="v_" + h, label_visibility="collapsed")
                              korr = st.text_input("Richtige Angabe des Kunden", value=alt.get("text", ""), key="vt_" + h, placeholder="Nur bei „geändert“") if wahl_v == "geändert" else alt.get("text", "")
                              if wahl_v != alt.get("status", "offen") or (korr or "") != alt.get("text", ""):
                                  ent["vorschlaege"][h] = {"satz": pt["satz"], "teil": pt.get("teil", ""), "abschnitt": pt["abschnitt"], "status": wahl_v, "text": korr or ""}; pj.speichere_entscheidungen(k, ent)
                          elif pt["typ"] == "quelle":
                              kd = pt.get("kd")
                              st.markdown(f"<span class='nr nr-quelle'>{pt['nr']}</span> **Quelle – kurz gegenlesen** <span class='gb-klein'>({pt['abschnitt']})</span>", unsafe_allow_html=True)
                              st.markdown(f"<span class='gb-klein'>Zitierte Stelle:</span><br><i>„{html.escape(str(pt['x'].get('zitat', ''))[:400])}“</i>", unsafe_allow_html=True)
                              if kd:
                                  st.markdown(f"<span class='gb-klein'>🌐 [{html.escape(kd.get('titel', ''))}]({kd.get('link', '')}) – <b>{html.escape(kd.get('quelle', '') or '')}</b> {kd.get('jahr') or ''}<br>Art der Quelle: {html.escape(kd.get('kategorie') or 'Fachartikel')}" + (f"<br>🔎 <b>Nachrecherche</b> zu: „{html.escape(str(kd.get('zu_frage') or ''))}“" if kd.get('anfrage') == 'Nachrecherche' else '') + "</span>", unsafe_allow_html=True)
                                  if kd.get("auszug"):
                                      with st.expander("Auszüge aus der Quelle (wörtlich)"):
                                          st.caption(kd["auszug"])
                                  frei = kd.get("status") == "freigegeben"
                                  ja = st.checkbox("Geprüft – Quelle passt und ist richtig wiedergegeben" if not frei else "Bereits freigegeben", value=frei or ent["quellen"].get(kd["id"], False), disabled=frei, key=f"q_{kd['id']}_{h}")
                                  if not frei and ja != ent["quellen"].get(kd["id"], False):
                                      ent["quellen"][kd["id"]] = ja; pj.speichere_entscheidungen(k, ent)
                              else:
                                  st.caption("Aus dem freigegebenen Quellenregister – bereits geprüft.")
                          else:
                              st.markdown(f"<span class='nr nr-hinweis'>{pt['nr']}</span> **Prüfhinweis** <span class='gb-klein'>({pt['abschnitt']})</span><br><span class='gb-klein'>„{html.escape(kurz)}“</span><br>→ {html.escape('; '.join(pt['x'].get('hinweise', [])))}", unsafe_allow_html=True)
                              erl = st.checkbox("erledigt", value=ent["hinweise"].get(h, False), key="h_" + h)
                              if erl != ent["hinweise"].get(h, False):
                                  ent["hinweise"][h] = erl; pj.speichere_entscheidungen(k, ent)
                  for q in fragen_t:
                      with st.container(border=True):
                          st.markdown(f"❓ **Frage an den Kunden** ({html.escape(str(q.get('adressat', '')).replace('Kunde: ', ''))}, Prio {q.get('prioritaet')})<br>{html.escape(q['frage'])}"
                                      + (f"<br><span class='gb-klein'>Antwort bis {q['antwort_bis']}</span>" if q.get("antwort_bis") else ""), unsafe_allow_html=True)
                          st.caption("Antwort unter „Neuer Input vom Kunden“ eintragen – per Treffen, Telefonat oder E-Mail.")
          if wahl == "C" and e.get("quellenverzeichnis"):
              st.markdown("##### Quellenverzeichnis")
              st.caption("Vom Code aus den geprüften Quelldaten erzeugt; die Nummern [n] im Text verweisen hierauf.")
              for z in e["quellenverzeichnis"]:
                  st.markdown(("⚠ " if "[OFFEN" in z or "ausstehend" in z else "") + z)
    with t[1]:
        st.markdown("**Der Projekt-Steckbrief beschreibt genau das Projekt des Kunden.** Er ist die Messlatte für den ganzen Antrag: Der Co-Pilot darf alles erklären und ausformulieren, "
                    "aber kein neues Ziel, kein anderes Verfahren und keinen anderen Zielwert einführen. Mit dem Kunden durchgehen, bei Bedarf bearbeiten und bestätigen – ab dem nächsten Treffen ist er verbindlich.")
        basis = (sb or {}).get("punkte") or [{"art": x.get("art"), "inhalt": x.get("inhalt"), "beleg": f"{x.get('quelle_dok')}: „{x.get('zitat', '')}“"} for x in e.get("steckbrief", [])]
        sb_edit = st.toggle("✏️ Steckbrief bearbeiten", key="sb_edit")
        if sb_edit:
            punkte_sb = steckbrief_bearbeiten(basis, e.get("dokumente", []), k)
        else:
            punkte_sb = basis
            steckbrief_ansicht(basis, e.get("dokumente", []))
        if not sb_edit:
            st.session_state.pop(f"sb_entwurf_{k}", None)
        c1, c2, c3 = st.columns([1, 1, 3])
        if c1.button("Entwurf speichern"):
            pj.speichere_steckbrief(k, punkte_sb, False); st.session_state.pop(f"sb_entwurf_{k}", None); st.success("Gespeichert (noch nicht bestätigt)."); st.rerun()
        if c2.button("✓ Steckbrief bestätigen", type="primary"):
            pj.speichere_steckbrief(k, punkte_sb, True); st.session_state.pop(f"sb_entwurf_{k}", None); st.success("Bestätigt – gilt ab dem nächsten Aktualisieren als verbindliche Grundlage."); st.rerun()
        c3.caption(("✅ Bestätigt am " + sb["datum"]) if (sb or {}).get("bestaetigt") else "Noch nicht bestätigt.")
    with t[2]:
        runde_jetzt = pm.get("runde")
        dok_titel = {d["id"]: d.get("titel", d["id"]) for d in e.get("dokumente", [])}
        if offene:
            eing, angefragt = pj.antworten_eingegangen(k), p.get("fragen_angefragt", {})
            def stand(q):
                if q["id"] in eing:
                    return "📥 Antwort eingegangen (" + eing[q["id"]] + ") – noch nicht eingearbeitet"
                if q.get("teilweise_runde") == runde_jetzt:
                    return "◐ teilweise beantwortet – Rest offen"
                if q.get("korrigiert"):
                    return "↩ von dir wieder geöffnet"
                if q["id"] in angefragt:
                    return f"✉️ per E-Mail angefragt am {angefragt[q['id']]['am']}" + (f" ({angefragt[q['id']].get('an')})" if angefragt[q['id']].get("an") else "")
                return "offen" if q.get("status") == "offen" else q.get("status", "")
            st.caption("Leitfaden für das nächste Gespräch oder die nächste Mail. Antworten müssen nicht zugeordnet werden – beim nächsten Lauf gleicht die KI die Notizen mit allen offenen Fragen ab.")
            for q in sorted(offene, key=lambda q: q.get("prioritaet", 3)):
                with st.container(border=True):
                    c_txt, c_knopf = st.columns([12, 2])
                    teil = [t_ for t_ in q.get("teilantworten") or [] if t_.get("runde") == runde_jetzt]
                    c_txt.markdown(f"""<span class="gb-chip">{q['id']}</span> <span class="gb-klein">Prio {q.get('prioritaet', '–')} · an {html.escape(str(q.get('adressat', '')).replace('Kunde: ', ''))} · {html.escape(stand(q))}</span>
<div style="font-weight:600;margin:4px 0">{html.escape(q['frage'])}</div>"""
                                   + (f"""<details class="gb-beleg"><summary><span class="gb-mehr" style="margin:0">◐ Was der Kunde schon gesagt hat</span></summary><div class="gb-beleg-voll">{'<br>'.join('„' + html.escape(t_['text']) + '“ – ' + html.escape(dok_titel.get(t_.get('dok'), t_.get('dok') or '')) for t_ in teil)}<br><span style="font-style:normal">Ursprüngliche Frage: {html.escape(q.get('frage_ursprung', ''))}</span></div></details>""" if teil else ""),
                                   unsafe_allow_html=True)
                    if c_knopf.button("✓ erledigt", key=f"qe_{q['id']}", help="Du weißt, dass die Frage geklärt ist – sie verschwindet aus der Liste."):
                        pj.frage_status_setzen(k, q["id"], "beantwortet"); st.rerun()
        else:
            st.info("Keine offenen Fragen.")
        jetzt_beantwortet = [q for q in alle_fragen if q.get("status") == "beantwortet" and q.get("beantwortet_runde") == runde_jetzt and runde_jetzt and runde_jetzt > 1]
        if jetzt_beantwortet:
            st.markdown(f"#### ✅ In diesem Stand beantwortet ({len(jetzt_beantwortet)})")
            st.caption("So hat die App die Antworten erkannt. Stimmt etwas nicht, öffne die Frage wieder – sie kommt dann zurück auf die Liste.")
            wie = {"KI-Abgleich": "von der KI in den Notizen gefunden", "Zuordnung": "von dir der Frage zugeordnet", "Wortvergleich": "per Wortvergleich erkannt"}
            for q in jetzt_beantwortet:
                with st.container(border=True):
                    c_txt, c_knopf = st.columns([12, 2])
                    c_txt.markdown(f"""<span class="gb-chip">{q['id']}</span> <span class="gb-klein">{html.escape(wie.get(q.get('erkannt'), ''))}{(' · ' + html.escape(dok_titel.get(q.get('antwort_dok'), ''))) if q.get('antwort_dok') else ''}</span>
<div style="font-weight:600;margin:4px 0">{html.escape(q.get('frage_ursprung') or q['frage'])}</div>
<div class="gb-beleg-voll">„{html.escape(str(q.get('antwort', '')))}“</div>""", unsafe_allow_html=True)
                    if c_knopf.button("↩ doch offen", key=f"qo_{q['id']}", help="Die Antwort reicht nicht – Frage wieder auf die Liste setzen."):
                        pj.frage_status_setzen(k, q["id"], "beim Kunden"); st.rerun()
        # ---- Ansprechpartner beim Kunden und Abstimmungsweg ----
        st.markdown("#### Ansprechpartner und Abstimmung")
        wege = ["gemischt", "Treffen", "E-Mail"]
        weg = st.radio("Wie klärt der Kunde offene Fragen am liebsten?", wege, index=wege.index(p.get("abstimmung", "gemischt")), horizontal=True,
                       help="Treffen: Fragen kommen auf die Tagesordnung. E-Mail: Fragen gehen gebündelt je Ansprechpartner per Mail. Gemischt: dringende per Mail, der Rest im Treffen.")
        kont = st.data_editor(pd.DataFrame(p.get("kontakte") or [], columns=["name", "rolle", "mail", "zustaendig"]), num_rows="dynamic", use_container_width=True, key="ed_kontakte",
                              column_config={"name": "Name", "rolle": "Funktion", "mail": "E-Mail",
                                             "zustaendig": st.column_config.SelectboxColumn("Zuständig für Fragen an", options=ZUSTAENDIG)})
        neu_k = [{k_: (None if pd.isna(v) else v) for k_, v in r.items()} for r in kont.to_dict("records") if str(r.get("name") or "").strip() and not pd.isna(r.get("name"))]
        if weg != p.get("abstimmung", "gemischt") or neu_k != (p.get("kontakte") or []):
            if st.button("Ansprechpartner speichern"):
                p["abstimmung"], p["kontakte"] = weg, neu_k; pj.speichere_projekt(k, p); st.success("Gespeichert."); st.rerun()
        if offene:
            st.markdown("#### E-Mails an den Kunden (Entwurf)")
            if p.get("abstimmung") == "Treffen":
                st.caption("Der Kunde klärt lieber im Treffen – die Fragen stehen auf der Tagesordnung. Entwürfe trotzdem verfügbar.")
            for m in pj.mail_entwuerfe(p, offene, p["stammdaten"].get("firma", "")):
                with st.expander(f"✉ An {m['an_name']} ({m['an_mail'] or 'keine Adresse hinterlegt'}) · {len(m['fragen'])} Fragen", expanded=False):
                    betreff = st.text_input("Betreff", m["betreff"], key="mb_" + m["schluessel"])
                    text = st.text_area("Text", m["text"], height=260, key="mt_" + m["schluessel"])
                    c1, c2, c3 = st.columns(3)
                    if m["an_mail"]:
                        c1.link_button("In Mailprogramm öffnen", pj.mailto(m["an_mail"], betreff, text))
                    with c2:
                        kopier_knopf("Text kopieren", text, "mk_" + m["schluessel"])
                    if c3.button("✓ Als gesendet markieren", key="mg_" + m["schluessel"], help="Die Fragen gelten dann als „per E-Mail angefragt“ – mit Datum."):
                        pj.mail_gesendet(k, m["an_name"], [q["id"] for q in m["fragen"]]); st.success("Vermerkt."); st.rerun()
            st.caption("Die Mails werden nicht automatisch versendet – der Berater prüft und schickt sie selbst. Die Antwortmail fügt er unter „Neuer Input vom Kunden“ ein.")
    with t[3]:
        st_pm = pmod.status(k)
        st.markdown(f"**Am Zug: {pm_ui.BALL[st_pm['ball']][0]}** – {html.escape(st_pm['schritt'])}  " + NL_ZEICHEN
                    + f"<span class='gb-klein'>Frist / Zieltermin: {html.escape(pm_ui.frist_text(st_pm))} · in Arbeit seit {st_pm['dauer_tage'] if st_pm['dauer_tage'] is not None else '–'} Tagen</span>",
                    unsafe_allow_html=True)
        pm_ui.projekt_ansicht(k, H, ort="tab")
        st.page_link(SEITEN["projekte"], label="→ Alle Anträge in der Projektübersicht", icon="🗂")
    with t[4]:
        gutachter_sicht(k, p, e, {"offene_stellen": (e.get("checks") or {}).get("offen", 0), "fragen": len(offene),
                                  "vorschlaege": (v_ok, len(vor)), "quellen": (q_ok, len(qu)), "hinweise": (h_ok, len(hin))})
    with t[5]:
        abbildungen_ansicht(k, p, e, alle_fragen, kandidaten)
    with t[6]:
        lo = pj.lauf_ordner(k)
        st.caption("Der Antrag enthält Belege, Quellen und Prüfhinweise als Kommentare am Rand. Der Beraterbericht fasst Projektstand, Fragen und Tagesordnung zusammen.")
        for datei, label_ in (("Antragsentwurf_Demo.docx", "Antrag (Word, mit Kommentaren)"), ("Beraterbericht.docx", "Beraterbericht (Word)"), ("projektakte.json", "Projektakte (Sicherung)")):
            if (lo / datei).exists():
                st.download_button(label_, (lo / datei).read_bytes(), file_name=datei, key="dl_" + datei)
    with t[7]:
        st.caption("Prüfpfad: Was in jedem Treffen eingegeben und entschieden wurde und was daraus im Antrag wurde. Grundlage sind die gespeicherten Eingaben je Lauf.")
        for v in reversed(pj.verlauf(k)):
            with st.expander(f"Stand {v['nr']} · {v['datum']} · Antrag {v['woerter']} Wörter · {v['offen'] if v['offen'] is not None else '–'} offene Stellen", expanded=v is pj.verlauf(k)[-1]):
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("**Eingegeben**")
                    if v["notizen"].strip(): st.markdown("*Input vom Kunden (Treffen, Telefonate, E-Mails)*"); st.text(v["notizen"])
                    if v["antworten"].strip(): st.markdown("*Antworten des Kunden und übernommene Entscheidungen*"); st.text(v["antworten"])
                    if v["unterlagen"].strip(): st.markdown("*Unterlagen*"); st.text(v["unterlagen"][:3000])
                    if v["eigene_quellen"].strip(): st.markdown("*Vom Berater eingebrachte Quellen*"); st.text(v["eigene_quellen"])
                with c2:
                    st.markdown("**Vom Berater entschieden (vor diesem Treffen)**")
                    if not (v["vorschlaege"] or v["quellen"]): st.caption("Keine Entscheidungen gespeichert.")
                    for x in v["vorschlaege"]:
                        st.markdown(f"- {'✓ bestätigt' if x['status'] == 'bestätigt' else ('✎ geändert' if x['status'] == 'geändert' else '✗ abgelehnt')} ({x.get('abschnitt', '')}): {x['satz']}" + (f" → *{x['text']}*" if x.get("text") else ""))
                    for q in v["quellen"]:
                        st.markdown(f"- 📚 Quelle freigegeben: {q.get('institution') or q.get('quelle') or ''} – {q.get('titel', q['id'])}" + (f" ([Link]({q['link']}))" if q.get("link") else ""))
                    st.markdown("**Ergebnis**")
                    if v["beantwortet"]: st.markdown("Beantwortet: " + ", ".join(q["id"] for q in v["beantwortet"]))
                    if v["neu_gefragt"]: st.markdown("Neu gefragt: " + ", ".join(f"{q['id']} ({q['frage'][:60]}…)" for q in v["neu_gefragt"]))
                    for datei, label_ in (("Antragsentwurf_Demo.docx", "Antrag dieses Stands"), ("Beraterbericht.docx", "Beraterbericht dieses Stands")):
                        if (v["ordner"] / datei).exists():
                            st.download_button(label_, (v["ordner"] / datei).read_bytes(), file_name=f"Treffen{v['nr']}_{datei}", key=f"vl_{v['nr']}_{datei}")


def foerdergrenzen(pl, r):
    """Grenzen der Richtlinie und Voraussetzungen – wie weit dieses Projekt sie nutzt (nur Regeln aus der Richtlinie)."""
    regeln = json.loads((pj.N8N / "knowledge" / "program" / "zim_foerderregeln.json").read_text(encoding="utf-8"))
    rw = next((x for x in regeln["regelwerke"] if x["id"] == (r.get("regelwerk") or "RL2025")), regeln["regelwerke"][0])
    kk, ein = (r.get("kosten") or {}), (r.get("einstufung") or {})
    eur = lambda v: "–" if v is None else f"{v:,.0f} €".replace(",", ".")
    gr, pot = kk.get("grenzen") or {}, kk.get("potenziell") or {}
    pk = pot.get("personalkosten") or 0

    def balken(titel, wert, grenze, fund):
        if not grenze:
            return
        anteil = min(1.0, (wert or 0) / grenze)
        c1, c2 = st.columns([2, 3])
        c1.markdown(f"**{titel}**<br><span class='gb-klein'>{eur(wert)} von max. {eur(grenze)} ({fund})</span>", unsafe_allow_html=True)
        c2.progress(anteil, text=f"{anteil * 100:.0f} %" + (" – über der Grenze, Überschuss nicht zuwendungsfähig" if (wert or 0) > grenze else ""))
    st.markdown("##### Grenzen der Richtlinie")
    balken("Förderfähige Kosten", pot.get("summe_zf"), gr.get("max_kosten_eur"), rw["max_zuwendungsfaehige_kosten_eur"]["fundstelle"])
    balken("Aufträge an Dritte", pot.get("auftraege"), (gr.get("auftraege_quote") or 0) * pk, rw["auftraege"]["fundstelle"] + ", 35 % der Personalkosten")
    balken("Sachkosten (Material, Geräte, Reisen)", pot.get("uebrige"), (gr.get("uebrige_quote") or 0) * pk, rw["uebrige_kosten"]["fundstelle"] + ", bis 100 % der Personalkosten")
    st.caption(f"Gehaltskosten je Person bis {eur(gr.get('gehalt_deckel_eur'))} pro Jahr ({rw['personal']['fundstelle']}). Ungenutzter Spielraum bis zu den Grenzen: prüfen, ob weitere reale, projektbezogene Kosten anfallen (Geräte, Material, Reisen, Aufträge) – nur tatsächliche Kosten ansetzen.")
    st.markdown("##### Voraussetzungen")
    pr_ = r.get("pruefungen", [])
    punkte = [("Antragsberechtigt (A3.1.1)", rw["antragsberechtigt"]["fundstelle"], ein.get("klasse") not in (None, "nicht_antragsberechtigt") and not ein.get("bedingt")),
              ("Projektbeginn erst nach bestätigtem Antragseingang", "Nr. 4.5.2 b", not any("Antragsdatum" in p["text"] and p["schwere"] == "fehler" for p in pr_)),
              ("Keine Förderung derselben Arbeiten aus anderen Programmen", "Nr. 4.5.2 a", not any("4.5.2 a" in (p.get("fundstelle") or "") and p["schwere"] in ("fehler", "warnung") for p in pr_)),
              ("Höchstens 2 ZIM-Bewilligungen in 12 Monaten", rw["max_bewilligungen_12_monate"]["fundstelle"], not any("Bewilligungen" in p["text"] and p["schwere"] == "fehler" for p in pr_)),
              ("KMU-Erklärung (inkl. verbundener/Partnerunternehmen) geprüft", "Nr. 6.1.1 a", ein.get("status") == "bestätigt")]
    for text_, fund, ok in punkte:
        st.markdown(f"{'✅' if ok else '⚠️'} {text_} <span class='gb-klein'>({fund})</span>", unsafe_allow_html=True)


# =====================================================================================
def planung_leer(p):
    sd = p.get("stammdaten", {})
    return {"hinweis": "", "projekt": {"antragsdatum": sd.get("antragsdatum"), "projektstart": sd.get("projektstart"), "laufzeit_monate": sd.get("laufzeit_monate")},
            "unternehmen": {"beschaeftigte": sd.get("beschaeftigte"), "plz": sd.get("plz"), "ort": sd.get("ort") or sd.get("standort")},
            "personal": [], "arbeitspakete": [], "andere_foerderungen": [], "finanzierung": {}}


GROESSEN = {"": "noch nicht bekannt", "klein": "kleines Unternehmen", "mittel": "mittleres Unternehmen", "nach_3_1_1_b": "weiteres mittelständisches Unternehmen (A3.1.1 b)"}


def fördersatz_eingaben(u, pr, sd):
    """Linke Spalte des Fördersatz-Checks: Größe, Gründung, Standort. Schreibt direkt in u (Unternehmen) und pr (Projekt)."""
    zahl0 = lambda v: int(v) if v not in (None, "") else 0
    st.markdown("**1 · Unternehmensgröße**")
    with st.expander("KMU-Angaben nach EU-Definition (inkl. verbundener und Partnerunternehmen)", expanded=bool(u.get("beschaeftigte_inkl_verbund"))):
        c = st.columns(2)
        u["beschaeftigte"] = c[0].number_input("Beschäftigte (eigene)", min_value=1, max_value=100000, value=u.get("beschaeftigte") or None, placeholder="unbekannt")
        u["beschaeftigte_inkl_verbund"] = c[1].number_input("Beschäftigte inkl. Verbund/Partner", min_value=1, max_value=100000, value=u.get("beschaeftigte_inkl_verbund") or None, placeholder="unbekannt")
        u["umsatz_eur"] = c[0].number_input("Jahresumsatz €", min_value=0, max_value=10**10, value=int(u["umsatz_eur"]) if u.get("umsatz_eur") else None, step=100000, placeholder="unbekannt")
        u["bilanzsumme_eur"] = c[1].number_input("Jahresbilanzsumme €", min_value=0, max_value=10**10, value=int(u["bilanzsumme_eur"]) if u.get("bilanzsumme_eur") else None, step=100000, placeholder="unbekannt")
        u["kmu_erklaerung_geprueft"] = st.checkbox("KMU-Erklärung geprüft", value=bool(u.get("kmu_erklaerung_geprueft")))
    if not u.get("beschaeftigte") and not u.get("beschaeftigte_inkl_verbund"):
        wahl = st.selectbox("Größenklasse (falls KMU-Angaben noch fehlen)", list(GROESSEN), index=list(GROESSEN).index(u.get("groesse_angabe") or ""), format_func=GROESSEN.get)
        u["groesse_angabe"] = wahl or None
    else:
        u["groesse_angabe"] = None
        st.caption("Größenklasse wird aus den KMU-Angaben ermittelt.")
    st.markdown("**2 · Gründung und Antrag**")
    c = st.columns(2)
    gd = c[0].date_input("Gründungsdatum", value=dt.date.fromisoformat(u["gruendungsdatum"]) if u.get("gruendungsdatum") else None, min_value=dt.date(1850, 1, 1), format="DD.MM.YYYY")
    u["gruendungsdatum"] = gd.isoformat() if gd else None
    ad = c[1].date_input("Antragsdatum (Prüfstichtag)", value=dt.date.fromisoformat(pr["antragsdatum"]) if pr.get("antragsdatum") else None, format="DD.MM.YYYY",
                         help="Stichtag für „jung“ und Fördergebiet. Ohne Datum: Vorprüfung zum heutigen Tag.")
    pr["antragsdatum"] = ad.isoformat() if ad else None
    st.markdown("**3 · Standort (Unternehmenssitz bzw. Betriebsstätte)**")
    c = st.columns([1, 2])
    plz = c[0].text_input("PLZ", u.get("plz") or sd.get("plz") or "", max_chars=5)
    ort = c[1].text_input("Ort", u.get("ort") or sd.get("ort") or sd.get("standort") or "")
    u["plz"], u["ort"] = plz.strip() or None, ort.strip() or None
    stichtag = pr.get("antragsdatum") or dt.date.today().isoformat()
    FELDER = ("weg", "plz", "ort", "ags", "gemeinde", "kreis", "kreis_name", "land", "zim_region", "fundstelle", "quelle", "datenstand", "gueltig_von", "gueltig_bis", "stichtag", "grund")

    def festlegen(ags_):
        """Bestätigte amtliche Gemeinde → Standort mit Regionalstatus (wirkt auf den Fördersatz)."""
        e_ = fg.standort_pruefen(plz, ort, ags=ags_, stichtag=stichtag)
        u["standort"] = {**{k_: e_.get(k_) for k_ in FELDER}, "bestaetigt": True, "bestaetigt_am": dt.date.today().isoformat()}
        u["grw_region"] = fg.als_grw(u["standort"])

    sto = u.get("standort") or {}
    p_norm = fg.plz_normalisieren(plz)
    if sto.get("bestaetigt") and sto.get("ags") and (sto.get("plz") or "") == (p_norm or ""):
        festlegen(sto["ags"])  # Status zum aktuellen Stichtag neu bestimmen
        c1, c2 = st.columns([4, 1])
        c1.success(f"Bestätigt: **{u['standort']['gemeinde']}** – {u['standort']['kreis_name']} ({u['standort']['land']})")
        if c2.button("ändern", key="sto_aendern"):
            u["standort"] = None; u["grw_region"] = None; pj.speichere_planung(st.session_state["projekt"], st.session_state["_pl"]); st.rerun()
    elif plz.strip():
        r = fg.plz_aufloesen(plz, ort)
        if r["status"] == "eindeutig":
            # Scheinbar eindeutig: Gemeinde vorschlagen, erst die Bestätigung ändert den Fördersatz
            opts = fg.gemeinden_zur_plz(plz, ort, r["kreis"])
            k_info = fg.kreis_info(r["kreis"]) or {}
            st.info(f"PLZ {r['plz']} gehört zum Kreis **{k_info.get('name', r['kreis'])}**. Bitte die amtliche Gemeinde bestätigen – erst dann zählt der Standort für den Fördersatz.")
            g = st.selectbox("Amtliche Gemeinde", opts, index=0 if opts else None, format_func=lambda x: f"{x['name']} – {x['kreis_name']}", key="gem_vorschlag")
            if g and st.button("✓ Gemeinde bestätigen", type="primary", key="gem_bestaetigen"):
                festlegen(g["ags"]); pj.speichere_planung(st.session_state["projekt"], st.session_state["_pl"]); st.rerun()
            u["standort"] = {"weg": "PLZ", "plz": r["plz"], "ort": ort, "kreis": r["kreis"], "kreis_name": k_info.get("name"), "land": k_info.get("land"),
                             "bestaetigt": False, "grund": ""}
        elif r["status"] == "ungueltig":
            st.warning("PLZ bitte fünfstellig eingeben."); u["standort"] = None
        else:
            # Mehrere Kreise oder kein Treffer: Auswahl der amtlichen Gemeinde (die Auswahl ist die Bestätigung)
            st.info(("Die PLZ liegt in mehreren Kreisen." if r["status"] == "mehrdeutig" else "PLZ nicht im Datensatz.") + " Bitte die amtliche Gemeinde wählen:")
            kreise = {x["kreis"] for x in r["kandidaten"]} or None
            such = st.text_input("Gemeinde suchen", ort or "", key="gem_such")
            opts = fg.gemeinden_suchen(such, kreise=kreise) if (kreise or len(such) >= 2) else []
            g = st.selectbox("Amtliche Gemeinde", opts, index=None, placeholder="bitte wählen", format_func=lambda x: f"{x['name']} – {x['kreis_name']} ({x['land']})", key="gem_auswahl") if opts else None
            if g:
                festlegen(g["ags"]); pj.speichere_planung(st.session_state["projekt"], st.session_state["_pl"]); st.rerun()
            u["standort"] = {"weg": "PLZ", "plz": r["plz"], "ort": ort, "bestaetigt": False, "grund": r.get("hinweis", "")}
    else:
        u["standort"] = None
    u["grw_region"] = fg.als_grw(u.get("standort"))


def fördersatz_ergebnis(e, u):
    """Rechte Spalte: voraussichtlicher Förderhöchstsatz mit Grund, Kreis, Quelle, Datenstand und Stichtag."""
    if not e:
        st.info("Noch nicht berechenbar."); return
    satz = e.get("anzeige") or "offen"
    farbe = "#0f766e" if e.get("foerdersatz") and not e.get("foerdersatz_moeglich_bis") and not e.get("bedingt") else "#b45309"
    m = re.match(r"^(\d+ %) Grundsatz, (.*)$", satz)
    gross, klein = (m.group(1), "Grundsatz – " + m.group(2)) if m else (satz.split(" – ")[0], " – ".join(satz.split(" – ")[1:]))
    sto = u.get("standort") or {}
    region = ({"ja": "✅ strukturschwache Region", "nein": "– keine strukturschwache Region", "ungeklärt": "❔ ungeklärt"}.get(sto.get("zim_region"), "❔ noch nicht geprüft")
              if sto.get("bestaetigt") else "⏳ Gemeinde noch nicht bestätigt – zählt noch nicht für den Fördersatz")
    st.markdown(f"""<div class="gb-karte" style="border-left:5px solid {farbe}">
<div class="gb-klein">Voraussichtlicher Förderhöchstsatz · ZIM-Einzelprojekt</div>
<div style="font-size:2.1rem;font-weight:800;color:{farbe};line-height:1.2;margin:4px 0">{html.escape(gross)}</div>
{('<div style="color:#b45309;font-weight:600">' + html.escape(klein) + '</div>') if klein else ''}
<div style="margin-top:6px">{html.escape(e.get('grund') or '')}</div>
<hr style="margin:10px 0;border:none;border-top:1px solid #e5e7eb">
<div class="gb-klein"><b>Standort:</b> {html.escape(sto.get('kreis_name') or '–')}{(' (' + html.escape(sto.get('kreis')) + ', ' + html.escape(sto.get('land') or '') + ')') if sto.get('kreis') else ''} · {region}
{('<br>bestätigte Gemeinde: ' + html.escape(sto.get('gemeinde') or '') + ' (' + html.escape(sto.get('ags') or '') + ')') if sto.get('bestaetigt') else ''}
{('<br>' + html.escape(sto.get('grund'))) if sto.get('grund') else ''}</div>
<div class="gb-klein" style="margin-top:6px"><b>Prüfstichtag:</b> {html.escape(e.get('stichtag') or '')} ({html.escape(e.get('stichtag_art') or '')})</div>
<div class="gb-klein" style="margin-top:6px"><b>Quellen:</b> ZIM-RL 2025 {html.escape(e.get('fundstelle') or '')}, Fn. 67–70{('; ' + html.escape(sto.get('fundstelle'))) if sto.get('fundstelle') else ''}
{('; Gebietsstand ' + html.escape(sto.get('datenstand') or '') + ', Kulisse gültig ' + html.escape(sto.get('gueltig_von') or '') + ' bis ' + html.escape(sto.get('gueltig_bis') or '')) if sto.get('datenstand') else ''}</div>
</div>""", unsafe_allow_html=True)
    if e.get("offen"):
        st.markdown("**Noch offen:** " + "; ".join(e["offen"]))
    with st.expander("Begründung im Detail"):
        for g in e.get("gruende", []):
            st.markdown("- " + g)
        st.caption("Die Gebietsliste stammt aus Anhang 5 des GRW-Koordinierungsrahmens ab Januar 2026 (die ZIM-Richtlinie verweist in Fn. 68 noch auf „Anhang 10“). "
                   "PLZ-Zuordnung: GeoNames (CC BY 4.0), Kreise und Gemeinden: Destatis GV-ISys. Ergebnis ist eine Vorprüfung – maßgeblich ist die Prüfung durch den Projektträger.")


def fördersatz_uebersicht(e, zf):
    """Alle Fördersätze für FuE-Einzelprojekte auf einen Blick; die zutreffende Zeile ist hervorgehoben."""
    fs = json.loads((pj.N8N / "knowledge" / "program" / "zim_foerderregeln.json").read_text(encoding="utf-8"))["regelwerke"][0]["foerdersaetze_einzelprojekt"]
    e = e or {}
    kl, satz, bis = e.get("klasse"), e.get("foerdersatz"), e.get("foerdersatz_moeglich_bis")
    grund = e.get("grund") or ""
    zeilen = [("Kleines Unternehmen", "jung: Gründung höchstens 10 Jahre vor Antrag", "klein_jung", kl == "klein" and satz == fs["klein_jung"] and "jung" in grund),
              ("Kleines Unternehmen", "Sitz in strukturschwacher Region (GRW-Kreis)", "klein_grw", kl == "klein" and satz == fs["klein_grw"] and "Region" in grund),
              ("Kleines Unternehmen", "älter als 10 Jahre, keine strukturschwache Region", "klein", kl == "klein" and satz == fs["klein"]),
              ("Mittleres Unternehmen", "Standort und Alter spielen keine Rolle", "mittel", kl == "mittel"),
              ("Weiteres mittelständisches Unternehmen", "unter 500 Beschäftigte inkl. verbundener Unternehmen (A3.1.1 b)", "nach_3_1_1_b", kl == "nach_3_1_1_b")]
    eur = lambda v: "–" if not v else f"{v:,.0f} €".replace(",", ".")
    html_z = ""
    for wer, wann, key, trifft in zeilen:
        moeglich = kl == "klein" and bis and key in ("klein_jung", "klein_grw") and not trifft
        stil = "background:#e6f4f1;font-weight:700" if trifft else ("background:#fff7ed" if moeglich else "")
        html_z += f'<tr style="{stil}"><td>{wer}</td><td>{wann}</td><td style="text-align:right;font-weight:700">{int(fs[key] * 100)} %</td></tr>'
    html_z += '<tr style="color:#6b7280"><td>Größeres Unternehmen</td><td>500 Beschäftigte oder mehr (inkl. verbundener Unternehmen)</td><td style="text-align:right">–</td></tr>'
    st.markdown("##### Fördersätze im Überblick")
    st.markdown(f"""<table style="width:100%;border-collapse:collapse;font-size:.92rem">
<thead><tr style="border-bottom:2px solid #dde4e8;text-align:left"><th>Unternehmen</th><th>Voraussetzung</th><th style="text-align:right">Fördersatz</th></tr></thead><tbody>{html_z}</tbody></table>""", unsafe_allow_html=True)
    st.caption("ZIM-Richtlinie 2025, Nr. 5.2.1 (FuE-Einzelprojekte). Grün: trifft auf dieses Projekt zu · orange: möglich, Angabe fehlt.")


def monat_label(start, n):
    """Projektmonat n → „8/27“ (Monat/Jahr), gezählt ab Projektstart; ohne Projektstart „M8“."""
    try:
        d = dt.date.fromisoformat(str(start)[:10])
    except (TypeError, ValueError):
        return f"M{n}"
    m = d.month - 1 + (int(n) - 1)
    return f"{m % 12 + 1}/{(d.year + m // 12) % 100:02d}"


def seite_planung():
    k = projekt_waehlen()
    if not k:
        st.info("Bitte zuerst ein Projekt anlegen."); return
    p = pj.projekt(k)
    sd = p.get("stammdaten", {})
    kopf(f"Projektplanung – {sd.get('firma', k)}", "Fördersatz, Arbeitsplan und Kosten – alles wird sofort und ohne KI berechnet")
    pl = pj.planung(k) or planung_leer(p)
    u, pr = pl.setdefault("unternehmen", {}), pl.setdefault("projekt", {})
    st.session_state["projekt"], st.session_state["_pl"] = k, pl
    t = st.tabs(["🏛 Fördersatz", "🧩 Arbeitsplan", "💶 Kosten & Förderung"])

    with t[0]:
        links, rechts = st.columns([5, 4], gap="large")
        with links:
            fördersatz_eingaben(u, pr, sd)
        with rechts:
            try:
                r0 = pj.rechne_planung(pl, sd)
            except Exception as ex:  # noqa: BLE001
                r0 = {}; st.error(f"Berechnung nicht möglich: {ex}")
            e = r0.get("einstufung")
            fördersatz_ergebnis(e, u)
        fördersatz_uebersicht(e, (((r0.get("kosten") or {}).get("potenziell")) or {}).get("zf_gedeckelt"))

    with t[1]:
        vorschlag_ap = (pj.ergebnis(k) or {}).get("arbeitsplan_vorschlag") or []
        if not pl.get("arbeitspakete") and vorschlag_ap:
            st.info(f"Der Antragsentwurf enthält bereits einen Arbeitsplan mit {len(vorschlag_ap)} Arbeitspaketen ({', '.join(a.get('id', '') for a in vorschlag_ap)}). "
                    "Übernimm ihn als Ausgangspunkt – Zeiträume, Personen und Personenmonate sind Vorschläge, die du mit dem Kunden abstimmst; "
                    "Namen und Gehälter fragt der Co-Pilot nach.")
            if st.button("🧩 Arbeitsplan aus dem Antragsentwurf übernehmen", type="primary"):
                pj.arbeitsplan_aus_antrag(k); st.rerun()
        if pl.get("arbeitspakete"):
            g = grafik.gantt(pl)
            if g is not None:
                st.altair_chart(g, use_container_width=True)
            ag = grafik.auslastung(pl)
            if ag is not None:
                st.markdown("##### Auslastung je Person und Monat")
                st.altair_chart(ag, use_container_width=True)
                st.caption("Rot = mehr verplant, als die Person verfügbar ist.")
        else:
            st.info("Noch keine Arbeitspakete – unten anlegen und speichern.")
        c = st.columns(3)
        frist_alt = p.get("abgabefrist")
        frist_neu = c[2].date_input("Abgabefrist / Zieltermin", value=dt.date.fromisoformat(frist_alt) if frist_alt else None, format="DD.MM.YYYY", help="Für Ampel und Antwortfristen der Kundenfragen; wird sofort gespeichert.")
        if (frist_neu.isoformat() if frist_neu else None) != frist_alt:
            p["abgabefrist"] = frist_neu.isoformat() if frist_neu else None; pj.speichere_projekt(k, p)
        pr["projektstart"] = (lambda d: d.isoformat() if d else None)(c[0].date_input("Projektstart", value=dt.date.fromisoformat(pr["projektstart"]) if pr.get("projektstart") else None, format="DD.MM.YYYY"))
        lz_regel = json.loads((pj.N8N / "knowledge" / "program" / "zim_foerderregeln.json").read_text(encoding="utf-8"))["regelwerke"][0].get("max_laufzeit_monate") or {}
        lz_max = int(lz_regel.get("wert") or 60)
        pr["laufzeit_monate"] = c[1].number_input("Laufzeit (Monate)", min_value=1, max_value=lz_max, value=min(lz_max, int(pr["laufzeit_monate"])) if pr.get("laufzeit_monate") else None,
                                                  placeholder="noch unbekannt",
                                                  help=(f"Höchstens {lz_max} Monate – {lz_regel.get('fundstelle', '')}" if lz_regel.get("wert") else "Die ZIM-Richtlinie nennt keine Höchstlaufzeit – Grenze in zim_foerderregeln.json festlegen."))
        n_mon = max([int(pr.get("laufzeit_monate") or 24)] + [int(a.get("ende_monat") or 0) for a in pl.get("arbeitspakete", [])])
        mlabels = [monat_label(pr.get("projektstart"), i) for i in range(1, n_mon + 1)]
        mindex = {lab: i + 1 for i, lab in enumerate(mlabels)}
        with st.expander("🧩 Arbeitspakete bearbeiten", expanded=not pl.get("arbeitspakete")):
            aps = [{"id": a["id"], "titel": a.get("titel"), "start_monat": monat_label(pr.get("projektstart"), a["start_monat"]) if a.get("start_monat") else None,
                    "ende_monat": monat_label(pr.get("projektstart"), a["ende_monat"]) if a.get("ende_monat") else None, "ziel": a.get("ziel"),
                    "taetigkeiten": "; ".join(a.get("taetigkeiten", [])), "meilensteine": "; ".join(f"M{m['monat']}: {m['text']}" for m in a.get("meilensteine", [])),
                    "freigabe": a.get("freigabe", "offen")} for a in pl.get("arbeitspakete", [])]
            dfa = st.data_editor(pd.DataFrame(aps, columns=["id", "titel", "start_monat", "ende_monat", "ziel", "taetigkeiten", "meilensteine", "freigabe"]), num_rows="dynamic", use_container_width=True, key="ed_ap",
                                 column_config={"id": "AP", "titel": "Titel", "start_monat": st.column_config.SelectboxColumn("Beginn (Monat/Jahr)", options=mlabels), "ende_monat": st.column_config.SelectboxColumn("Ende (Monat/Jahr)", options=mlabels),
                                                "ziel": "Technisches Ziel", "taetigkeiten": "Tätigkeiten (mit ; trennen)", "meilensteine": "Meilensteine (M8: Text; …)",
                                                "freigabe": st.column_config.SelectboxColumn("Freigabe", options=["offen", "Kunde bestätigt", "Berater freigegeben"])})
        with st.expander("👥 Personal und Personaleinsatz"):
            st.caption("Namen, Qualifikation, Gehälter und Verfügbarkeit liefert der Kunde – fehlt etwas, fragt der Co-Pilot automatisch nach. "
                       "Diese Angaben stehen im Antrag (Teil C) und können geprüft werden: Vorschläge der KI immer mit dem Kunden abstimmen, du entscheidest.")
            dfp = pd.DataFrame(pl.get("personal") or [], columns=["id", "name", "rolle", "qualifikation", "jahresgehalt_eur", "ag_beitraege_eur", "status", "verfuegbarkeit_pm_pro_monat", "produktive_jahresstunden", "ist_geschaeftsfuehrung"])
            for spalte_ in ("name", "qualifikation"):  # leere Spalten wären sonst Zahlen (NaN) – Textfelder brauchen Text
                dfp[spalte_] = dfp[spalte_].where(dfp[spalte_].notna(), "").astype(str)
            dfp = st.data_editor(dfp, num_rows="dynamic", use_container_width=True, key="ed_personal", column_config={
                "id": "Kürzel (z. B. P1)", "name": "Name (vom Kunden)", "rolle": "Rolle / Funktion", "qualifikation": st.column_config.TextColumn("Qualifikation (Abschluss, Erfahrung)", width="large"), "jahresgehalt_eur": st.column_config.NumberColumn("Bruttogehalt €/Jahr"),
                "ag_beitraege_eur": st.column_config.NumberColumn("AG-Anteile €/Jahr"), "status": st.column_config.SelectboxColumn("Status", options=STATUS),
                "verfuegbarkeit_pm_pro_monat": st.column_config.NumberColumn("Verfügbar PM/Monat", min_value=0.0, max_value=1.0, step=0.1),
                "produktive_jahresstunden": st.column_config.NumberColumn("Prod. Stunden/Jahr"), "ist_geschaeftsfuehrung": st.column_config.CheckboxColumn("GF/Inhaber")})
            st.markdown("**Wer arbeitet wie viel in welchem Arbeitspaket?**")
            einsatz = [{"ap": a["id"], "person": z["person"], "pm": z["pm"]} for a in pl.get("arbeitspakete", []) for z in a.get("personal", [])]
            dfe = st.data_editor(pd.DataFrame(einsatz, columns=["ap", "person", "pm"]), num_rows="dynamic", use_container_width=True, key="ed_einsatz",
                                 column_config={"ap": "AP", "person": "Person (Kürzel)", "pm": st.column_config.NumberColumn("Personenmonate", min_value=0.0, step=0.5)})
        vorschlaege_k = kostenvorschlaege_offen(k, pl)
        with st.expander(f"💶 Sach- und Fremdkosten{f' · 💡 {len(vorschlaege_k)} Vorschläge des Co-Piloten' if vorschlaege_k else ''}", expanded=bool(vorschlaege_k)):
            kostenvorschlaege_ansicht(k, pl, vorschlaege_k)
            kosten = [{"ap": a["id"], "kategorie": kk.get("kategorie"), "bezeichnung": kk.get("bezeichnung"), "betrag_eur": kk.get("betrag_eur"), "status": kk.get("status"),
                       "begruendung": kk.get("begruendung"), "auftrag_art": kk.get("auftrag_art"), "angebot_vorhanden": bool(kk.get("angebot_vorhanden")), "bereits_gefoerdert": kk.get("bereits_gefoerdert"),
                       **{f: (kk.get("geraet") or {}).get(f) for f in ("anschaffung_eur", "nutzungsdauer_monate", "nutzungsmonate", "nutzungsanteil")}}
                      for a in pl.get("arbeitspakete", []) for kk in a.get("kosten", [])]
            dfk = st.data_editor(pd.DataFrame(kosten, columns=["ap", "kategorie", "bezeichnung", "betrag_eur", "status", "begruendung", "auftrag_art", "angebot_vorhanden", "bereits_gefoerdert", "anschaffung_eur", "nutzungsdauer_monate", "nutzungsmonate", "nutzungsanteil"]),
                                 num_rows="dynamic", use_container_width=True, key="ed_kosten", column_config={
                                     "ap": "AP", "kategorie": st.column_config.SelectboxColumn("Kategorie", options=["material", "geraet", "reise", "sonstige", "auftrag"]),
                                     "bezeichnung": "Bezeichnung", "betrag_eur": st.column_config.NumberColumn("Betrag €"), "status": st.column_config.SelectboxColumn("Status", options=STATUS),
                                     "begruendung": "Projektbezug / Begründung", "auftrag_art": st.column_config.SelectboxColumn("Auftragsart", options=["allgemein", "fue_auftrag", "personalaufnahme", "beratung"]),
                                     "angebot_vorhanden": st.column_config.CheckboxColumn("Angebot liegt vor"), "bereits_gefoerdert": "Anderweitig gefördert (wo?)",
                                     "anschaffung_eur": st.column_config.NumberColumn("Gerät: Anschaffung €"), "nutzungsdauer_monate": st.column_config.NumberColumn("Gerät: Nutzungsdauer (Mon.)"),
                                     "nutzungsmonate": st.column_config.NumberColumn("Gerät: Nutzung im Projekt (Mon.)"), "nutzungsanteil": st.column_config.NumberColumn("Gerät: Anteil (0–1)", min_value=0.0, max_value=1.0, step=0.05)})
            st.caption("Geräte: Betrag oder Anschaffung, Nutzungsdauer, Nutzung im Projekt und Anteil – dann wird die anteilige Abschreibung gerechnet (vorläufig).")

    def zahl(v):
        return None if v is None or (isinstance(v, float) and pd.isna(v)) or v == "" else (int(v) if float(v).is_integer() else float(v))

    GERAET = ("anschaffung_eur", "nutzungsdauer_monate", "nutzungsmonate", "nutzungsanteil")

    def kosten_zeile(z):
        k2 = {kk: (zahl(v) if kk == "betrag_eur" else (None if isinstance(v, float) and pd.isna(v) else v)) for kk, v in z.items() if kk != "ap" and kk not in GERAET}
        g = {f: zahl(z.get(f)) for f in GERAET}
        if any(v is not None for v in g.values()):
            k2["geraet"] = g
        return {kk: v for kk, v in k2.items() if v is not None}

    def bauen():
        neu = dict(pl)
        neu["personal"] = [{kk: (zahl(v) if kk in ("jahresgehalt_eur", "ag_beitraege_eur", "verfuegbarkeit_pm_pro_monat", "produktive_jahresstunden") else (v if not (isinstance(v, float) and pd.isna(v)) else None))
                            for kk, v in r.items()} for r in dfp.to_dict("records") if r.get("id")]
        aps_neu = []
        for r in dfa.to_dict("records"):
            if not r.get("id"):
                continue
            ms = [{"monat": int(m.group(1)), "text": m.group(2).strip()} for m in re.finditer(r"M\s*(\d+)\s*:\s*([^;]+)", str(r.get("meilensteine") or ""))]
            aps_neu.append({"id": r["id"], "titel": r.get("titel") or "", "start_monat": mindex.get(r.get("start_monat")), "ende_monat": mindex.get(r.get("ende_monat")), "ziel": r.get("ziel") or "",
                            "taetigkeiten": [x.strip() for x in str(r.get("taetigkeiten") or "").split(";") if x.strip()], "meilensteine": ms, "freigabe": r.get("freigabe") or "offen",
                            "personal": [{"person": z["person"], "pm": zahl(z["pm"])} for z in dfe.to_dict("records") if z.get("ap") == r["id"] and z.get("person")],
                            "kosten": [kosten_zeile(z) for z in dfk.to_dict("records") if z.get("ap") == r["id"] and z.get("bezeichnung")]})
        neu["arbeitspakete"] = aps_neu
        return neu

    with t[2]:
        try:
            r = pj.rechne_planung(pl, sd)
        except Exception as ex:  # noqa: BLE001
            r = None; st.error(f"Berechnung nicht möglich: {ex}")
        kk = (r or {}).get("kosten") or {}
        if kk:
            eur = lambda v: "–" if v is None else f"{v:,.0f} €".replace(",", ".")
            ein = r.get("einstufung") or {}
            c = st.columns(4)
            c[0].metric("Projektkosten", eur(kk.get("geplant_gesamt_eur")), help="Alle geplanten Kosten des Projekts")
            c[1].metric("davon förderfähig", eur(kk.get("potenziell", {}).get("zf_gedeckelt")), help="Der Teil der Kosten, den ZIM anerkennt (Grenzen der Richtlinie beachtet)")
            c[2].metric("ZIM-Zuschuss", eur(kk.get("zuwendung_eur")), help=f"förderfähige Kosten × Fördersatz ({ein.get('anzeige', '')})")
            if kk.get("zuwendung_bis_eur"):
                c[2].caption(f"bis {eur(kk['zuwendung_bis_eur'])} – {ein.get('anzeige', '')}")
            c[3].metric("Eigenanteil", eur(kk.get("eigenanteil_eur")))
            if r.get("jahresplan"):
                SP = [("jahr", "Jahr"), ("personal_eur", "Personal"), ("auftraege_eur", "Aufträge an Dritte"), ("uebrige_eur", "Sachkosten"), ("geplant_eur", "Projektkosten"),
                      ("zuwendungsfaehig_eur", "davon förderfähig"), ("zuwendung_eur", "ZIM-Zuschuss"), ("eigenanteil_eur", "Eigenanteil")]
                jp = pd.DataFrame(r["jahresplan"])
                jp = jp[[k_ for k_, _ in SP if k_ in jp.columns]]
                exakt = {"geplant_eur": kk.get("geplant_gesamt_eur"), "zuwendungsfaehig_eur": (kk.get("potenziell") or {}).get("zf_gedeckelt"),
                         "zuwendung_eur": kk.get("zuwendung_eur"), "eigenanteil_eur": kk.get("eigenanteil_eur")}
                summe = {k_: ("Gesamt" if k_ == "jahr" else (exakt.get(k_) if exakt.get(k_) is not None else jp[k_].sum())) for k_ in jp.columns}
                jp = pd.concat([jp.astype(object), pd.DataFrame([summe])], ignore_index=True)
                jp = jp.apply(lambda s_: s_.map(lambda v: f"{v:,.0f} €".replace(",", ".") if isinstance(v, (int, float)) and s_.name != "jahr" else str(v)))
                st.dataframe(jp.rename(columns=dict(SP)).style.apply(lambda z: ["font-weight:700;background-color:#e6f4f1" if z["Jahr"] == "Gesamt" else "" for _ in z], axis=1),
                             hide_index=True, use_container_width=True)
                st.caption("**Personal:** Personenmonate × Gehalt · **Aufträge an Dritte:** z. B. Prüfinstitut, Ingenieurbüro · **Sachkosten:** Material, Geräte (anteilige Abschreibung), Reisen – "
                           "in der Richtlinie „übrige Kosten“ · **Eigenanteil:** was das Unternehmen selbst trägt (Projektkosten − Zuschuss).")
            foerdergrenzen(pl, r)
            ausschoepfung(r)
            z = r.get("zaehler", {})
            with st.expander(f"Prüfung der Planung: {z.get('fehler', 0)} Fehler · {z.get('warnung', 0)} Warnungen · {z.get('offen', 0)} offene Punkte"):
                for x in sorted(r.get("pruefungen", []), key=lambda x: ["fehler", "warnung", "offen", "info"].index(x["schwere"])):
                    if x["schwere"] != "info":
                        st.markdown(f"{ {'fehler': '⛔', 'warnung': '⚠️', 'offen': '◻️'}[x['schwere']] } {x['text']} <span class='gb-klein'>{x.get('fundstelle', '')}</span>", unsafe_allow_html=True)
        else:
            st.info("Noch keine Kosten – erst Arbeitspakete, Personal und Personaleinsatz im Reiter „Arbeitsplan“ eintragen.")

    st.divider()
    if st.session_state.pop("_sync_meldung", None):
        st.success(st.session_state.pop("_sync_text", "Gespeichert."))
    if st.button("💾 Speichern", type="primary", help="Speichert die Planung und aktualisiert den aktuellen Antrag (ohne KI)."):
        alt_pl, neu_pl = pj.planung(k), bauen()
        pj.speichere_planung(k, neu_pl)
        # Termine und Laufzeit auch in die Stammdaten übernehmen (die liest der Co-Pilot im nächsten Lauf)
        p2 = pj.projekt(k); sd2 = p2.setdefault("stammdaten", {})
        for f_ in ("antragsdatum", "projektstart", "laufzeit_monate"):
            if (neu_pl.get("projekt") or {}).get(f_):
                sd2[f_] = neu_pl["projekt"][f_]
        pj.speichere_projekt(k, p2)
        txt, aend = "", []
        try:
            if pj.laeufe(k) and pj.planung_aendert_arbeitsplan(alt_pl, neu_pl):
                with st.spinner("Der Arbeitsplan hat sich geändert – der Text von Teil C wird angepasst (ca. 30–60 Sekunden) …"):
                    aend = pj.teil_c_an_planung(k, alt_pl)
            with st.spinner("Antrag und Word-Dateien werden aktualisiert …"):
                nr = pj.antrag_aktualisieren(k)
            txt = (f"Gespeichert. Antrag (Stand {nr}) ist aktuell – Tabellen, Kosten, Prüfungen"
                   + (" und der Text von Teil C (" + "; ".join(aend[:4]) + ")" if aend else "") + ". Die Word-Dateien sind aktualisiert.") if nr                 else "Gespeichert. (Noch kein Antrag vorhanden – die Planung fließt in den ersten Lauf ein.)"
        except Exception as ex:  # noqa: BLE001
            txt = f"Gespeichert, aber der Antrag konnte nicht vollständig aktualisiert werden: {ex}"
        st.session_state["_sync_meldung"], st.session_state["_sync_text"] = True, txt
        st.rerun()


NL_ZEICHEN = chr(10)
H = {"kopf": kopf, "kopier_knopf": kopier_knopf, "stand_kennzahlen": stand_kennzahlen}  # Helfer für pm_ui
SEITEN = {
    "projekte": st.Page(seite_projekte, title="Projekte", icon="🗂", default=True, url_path="projekte"),
    "treffen": st.Page(seite_treffen, title="Neuer Input vom Kunden", icon="📥", url_path="input"),
    "ergebnis": st.Page(seite_ergebnis, title="Ergebnis prüfen", icon="✅", url_path="ergebnis"),
    "planung": st.Page(seite_planung, title="Projektplanung", icon="📊", url_path="planung"),
}
H["SEITEN"] = SEITEN
st.sidebar.markdown("### 🔎 Glasbox\n**ZIM-Co-Pilot** · Berater")
nav = st.navigation(list(SEITEN.values()))
nav.run()
