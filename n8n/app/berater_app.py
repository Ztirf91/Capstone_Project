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

st.set_page_config(page_title="Glasbox · ZIM-Co-Pilot", page_icon="🔎", layout="wide")
st.markdown("""<style>
:root { --gb: #0f766e; }
.block-container { padding-top: 1.6rem; max-width: 1250px; }
h1, h2, h3 { color: #12312e; }
.gb-kopf { background: linear-gradient(90deg, #0f766e, #155e75); color: #fff; padding: 14px 20px; border-radius: 12px; margin-bottom: 14px; }
.gb-kopf b { font-size: 1.25rem; } .gb-kopf span { opacity: .85; }
.gb-karte { border: 1px solid #dde4e8; border-radius: 12px; padding: 14px 16px; background: #fff; height: 100%; }
.gb-karte h4 { margin: 0 0 4px 0; } .gb-klein { color: #5b6b73; font-size: .88rem; }
.gb-text { line-height: 1.7; font-size: 1rem; text-align: justify; }
.gb-text .best { background: #ccf3f3; border-radius: 3px; }
.gb-text .offen { background: #fff1a8; border-radius: 3px; }
.gb-text .pruef { text-decoration: underline wavy #d97706; text-underline-offset: 3px; }
.gb-text .beleg { border-bottom: 1px dotted #0f766e; }
.gb-text .quelle { border-bottom: 2px solid #2563eb; }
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
.gb-art { display: inline-block; font-size: .72rem; font-weight: 700; padding: 2px 9px; border-radius: 99px; background: #e0f2f1; color: #0f766e; margin-bottom: 6px; letter-spacing: .02em; }
</style>""", unsafe_allow_html=True)

STATUS = ["bestätigt", "Schätzung Kunde", "Benchmark", "offen"]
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
    st.sidebar.caption(f"{sym} {txt} · {len(pj.laeufe(k))} Treffen")
    return k


# =====================================================================================
def seite_projekte():
    kopf("Projekte", "Alle Anträge im Überblick – Frist, offene Punkte, Stand")
    with st.expander("🧭 So funktioniert der Co-Pilot", expanded=not st.session_state.get("hilfe_gesehen")):
        st.session_state["hilfe_gesehen"] = True
        stufen = [("Verstehen", ["🔍 Analyse", "🌐 Quellen"]), ("Schreiben", ["🔬 Technik", "📈 Markt"]), ("Schärfen", ["🔎 Nachrecherche", "⚖️ Gutachter", "✍️ Lektor", "✅ Prüfcode"])]
        kette = "".join(f'<div class="gb-stufe"><b>{n}</b><div>' + "".join(f"<span>{x}</span>" for x in xs) + "</div></div>" for n, xs in stufen)
        st.markdown(f"""<div class="gb-prozess">
<div class="gb-phase"><div class="gb-icon">📝</div><div class="gb-ph-titel">Treffen erfassen</div><div class="gb-ph-text">Notizen, Antworten des Kunden, Unterlagen</div><div class="gb-wer">Berater</div></div>
<div class="gb-verb">➜</div>
<div class="gb-phase ki"><div class="gb-icon">🤖</div><div class="gb-ph-titel">Co-Pilot schreibt den Antrag</div><div class="gb-ph-text">ca. 10 Minuten</div>
<div class="gb-kette">{kette}</div><div class="gb-wer">KI + Prüfcode</div></div>
<div class="gb-verb">➜</div>
<div class="gb-phase"><div class="gb-icon">✔️</div><div class="gb-ph-titel">Prüfen</div><div class="gb-ph-text">Vorschläge, Quellen und Hinweise abhaken</div><div class="gb-wer">Berater</div></div>
<div class="gb-verb">➜</div>
<div class="gb-phase"><div class="gb-icon">✉️</div><div class="gb-ph-titel">Fragen klären</div><div class="gb-ph-text">per Mail oder im nächsten Treffen</div><div class="gb-wer">Kunde</div></div>
</div><div class="gb-schleife"></div><div class="gb-schleife-text">↻ nächstes Treffen – der Antrag wächst, bis er einreichungsreif ist</div>
<div class="gb-vertrauen"><div>🔒 <b>Nichts erfunden</b> – keine Fakten, Zahlen oder Quellen</div><div>🔗 <b>Alles belegt</b> – jede Quelle vom Code geprüft, jeder Satz nachvollziehbar</div><div>🧑‍💼 <b>Sie entscheiden</b> – Vorschläge sind markiert, nichts wird ohne Sie eingereicht</div></div>""", unsafe_allow_html=True)
    alle = pj.projekte()
    if not alle:
        st.info("Noch keine Projekte. Lege ein neues an oder lade den Testfall FaserKreis (synthetisch) mit ihrem letzten Ergebnis.")
        if st.button("Testfall FaserKreis laden", type="primary"):
            st.success("Angelegt: " + ", ".join(pj.demo_anlegen())); st.rerun()
    spalten = st.columns(3)
    for i, k in enumerate(alle):
        p, e = pj.projekt(k), pj.ergebnis(k)
        sym, txt, tage, offen = pj.ampel(k)
        woerter = sum(len(re.sub(r"\[OFFEN[^\]]*\]", " ", a.get("antragstext", "")).split()) for a in (e or {}).get("abschnitte", []))
        with spalten[i % 3]:
            st.markdown(f"""<div class="gb-karte"><div class="gb-art">{html.escape(pj.antragsart_name(p))}</div><h4>{sym} {html.escape(p['stammdaten'].get('firma', k))}</h4>
<div class="gb-klein">{html.escape(p['stammdaten'].get('standort', '') or '')} · Frist: {html.escape(str(p.get('abgabefrist') or '–'))} ({html.escape(txt)})</div>
<div style="margin-top:8px">Treffen: <b>{len(pj.laeufe(k))}</b> · Antrag: <b>{woerter}</b> Wörter · offene Fragen: <b>{offen if offen is not None else '–'}</b></div>
<div class="gb-klein">{html.escape(p.get('hinweis', ''))}</div></div>""", unsafe_allow_html=True)
            if st.button("Öffnen", key="oeffnen_" + k, use_container_width=True):
                st.session_state["projekt"] = k; st.switch_page(SEITEN["ergebnis"])
    st.divider()
    with st.expander("➕ Neues Projekt anlegen"):
        with st.form("neu"):
            art = st.selectbox("Art des Antrags *", list(pj.ANTRAGSARTEN), format_func=lambda x: pj.ANTRAGSARTEN[x], help="Weitere Förderprogramme folgen.")
            c1, c2 = st.columns(2)
            firma = c1.text_input("Firma *")
            cc = c2.columns([1, 2]); plz = cc[0].text_input("PLZ *", max_chars=5); ort = cc[1].text_input("Ort *")
            besch = c1.number_input("Beschäftigte (inkl. verbundener Unternehmen)", 0, 100000, 0)
            frist = c2.date_input("Abgabefrist / Zieltermin", value=None)
            antrag = c1.date_input("Geplantes Antragsdatum", value=None); start = c2.date_input("Geplanter Projektstart", value=None)
            lz = c1.number_input("Laufzeit (Monate)", 0, 60, 24)
            if st.form_submit_button("Anlegen", type="primary") and firma.strip():
                sd = {"firma": firma.strip(), "standort": ort.strip(), "plz": fg.plz_normalisieren(plz) or plz.strip(), "ort": ort.strip(), "beschaeftigte": besch or None, "laufzeit_monate": lz or None,
                      "antragsdatum": antrag.isoformat() if antrag else None, "projektstart": start.isoformat() if start else None}
                k = pj.neues_projekt({x: y for x, y in sd.items() if y not in (None, "")}, frist.isoformat() if frist else None, art)
                st.session_state["projekt"] = k; st.success("Projekt angelegt – jetzt das erste Treffen erfassen."); st.switch_page(SEITEN["treffen"])


# =====================================================================================
def seite_treffen():
    k = projekt_waehlen()
    if not k:
        st.info("Bitte zuerst ein Projekt anlegen."); return
    p, e = pj.projekt(k), pj.ergebnis(k)
    nr = len(pj.laeufe(k)) + 1
    kopf(f"Treffen {nr} erfassen – {p['stammdaten'].get('firma', k)}", "Neues Material eintragen – der Antrag wird damit fortgeschrieben")
    status = pj.lauf_status(k)
    if status:
        zustand, fort, erledigt, log = status
        if zustand == "läuft":
            st.progress(fort, text="Antrag wird aktualisiert … erledigt: " + (", ".join(erledigt) or "Vorbereitung") + " · dauert etwa 20–30 Minuten")
            with st.expander("Protokoll"):
                st.code(log or "…")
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
    offene = (e or {}).get("projektmanagement", {}).get("offene_fragen", [])
    with st.form("treffen"):
        c1, c2 = st.columns([1, 3])
        datum = c1.date_input("Datum des Treffens")
        notizen = c2.text_area("Gesprächsnotizen dieses Treffens", height=160, placeholder="Frei, so wie nach dem Gespräch notiert …")
        antworten = {}
        if offene:
            st.markdown("**Antworten des Kunden auf offene Fragen**")
            for q in sorted(offene, key=lambda x: x.get("prioritaet", 3)):
                antworten[q["id"]] = st.text_area(f"{q['id']} · {q['frage']}", key="a_" + q["id"], height=68,
                                                  help=f"An: {q.get('adressat', '')} · Priorität {q.get('prioritaet')} · {q.get('warum', '')}")
        st.markdown("**Neue Unterlagen**")
        dateien = st.file_uploader("Dateien (txt, md, docx, pdf)", accept_multiple_files=True)
        unterlagen = st.text_area("… oder Text einfügen", height=90)
        quellen = st.text_area("Selbst recherchierte, geprüfte Quellen (optional, Quelle + wörtlicher Auszug)", height=70)
        ueb, freig = pj.uebernahme_text(k)
        st.info("Wird automatisch übernommen: " + (f"{ueb.count(chr(10)) + 1 if ueb else 0} Entscheidungen zu Vorschlägen" ) + (f" · Quellen freigeben: {freig}" if freig else "")
                + (" · Projektplanung" if pj.planung(k) else "") + (" · Projektakte aus Treffen " + str(nr - 1) if nr > 1 else ""))
        go = st.form_submit_button("Antrag aktualisieren", type="primary")
    if go:
        texte = [unterlagen] + [f"[{d.name}]\n" + pj.text_aus_datei(d.name, d.getvalue()) for d in (dateien or [])]
        antw = "\n".join(f"{qid} ({next(q['frage'] for q in offene if q['id'] == qid)}): {t.strip()}" for qid, t in antworten.items() if t.strip())
        if not (notizen.strip() or antw or "".join(texte).strip() or quellen.strip() or ueb):
            st.warning("Kein neues Material eingetragen."); return
        pj.starte_lauf(k, datum.isoformat(), notizen, antw, "\n\n".join(t for t in texte if t.strip()), quellen)
        st.rerun()


# =====================================================================================
def kandidat_fuer(zitat, kandidaten):
    z = re.sub(r"\s+", " ", str(zitat or "")).lower()[:40]
    if len(z) < 10:
        return None
    for kd in kandidaten:
        if z in re.sub(r"\s+", " ", (kd.get("titel", "") + " " + (kd.get("abstract") or "") + " " + (kd.get("zitat_geprueft") or ""))).lower():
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
        return re.sub(r"\s*–.*$", "", t)
    return {"N": "Gesprächsnotizen", "U": "Unterlagen des Kunden", "B": "Fassung des Beraters"}.get(did[:1], did or "Angabe des Beraters")


def beleg_lesbar(beleg, dokumente):
    """„N1/R1: „Zitat““ → („Gesprächsnotizen, Treffen 1 · Freigegebene Quellen“, „Zitat“)"""
    m = re.match(r"^\s*([A-Z][A-Z0-9]*(?:\s*[/,]\s*[A-Z][A-Z0-9]*)*)\s*:\s*(.*)$", str(beleg or ""), re.S)
    if not m:
        return (str(beleg or "Angabe des Beraters"), "")
    namen = " · ".join(dict.fromkeys(dok_lesbar(x, dokumente) for x in re.split(r"\s*[/,]\s*", m.group(1))))
    return namen, m.group(2).strip().strip("„“\"")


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
                       f'<div class="gb-klein" style="margin-top:3px">📎 {html.escape(quelle)}'
                       + (f' – <i>„{html.escape(zitat[:220])}{"…" if len(zitat) > 220 else ""}“</i>' if zitat and zitat != (x.get("inhalt") or "").strip() else "")
                       + "</div></div>")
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
        if x.get("hinweise"):
            punkte.append({"typ": "hinweis", "satz": s, "x": x})
    punkte.sort(key=lambda p: text.find(p["satz"]))
    for i, p in enumerate(punkte):
        p["nr"] = i + 1
    fragen = [q for q in offene_fragen if a["id"] in (q.get("abschnitte") or [])]
    return punkte, fragen


def antrag_html(a, punkte):
    t = a.get("antragstext", "") or ""
    belegt = {x["satz"]: x for x in a.get("aussagen", []) if x.get("herkunft") == "Kundenangabe" and x.get("zitat") and not x.get("gesperrt")}
    nach_satz = {}
    for p in punkte:
        nach_satz.setdefault(p["satz"], []).append(p)
    alle = list(dict.fromkeys([p["satz"] for p in punkte] + list(belegt)))
    platz = {}
    for n, s in enumerate(alle):
        if s not in t:
            continue
        ps = nach_satz.get(s, [])
        kl = (["best"] if any(p["typ"] == "vorschlag" for p in ps) else []) + (["pruef"] if any(p["typ"] == "hinweis" for p in ps) else []) \
            + (["quelle"] if any(p["typ"] == "quelle" for p in ps) else []) + (["beleg"] if s in belegt and not ps else [])
        tip = f"Beleg aus {belegt[s].get('quelle_name') or 'den Unterlagen'}: „{belegt[s].get('zitat', '')[:200]}“" if s in belegt else ""
        marken = "".join(f'<sup class="nr nr-{p["typ"]}">{p["nr"]}</sup>' for p in ps)
        t = t.replace(s, f"\x01{n}\x02", 1)
        platz[n] = f'<span class="{" ".join(kl)}" title="{html.escape(tip)}">{html.escape(s)}</span>{marken}'
    h = html.escape(t)
    h = re.sub(r"\[OFFEN[^\]]*\]", lambda m: f'<span class="offen">{m.group(0)}</span>', h)
    h = re.sub("\x01(\\d+)\x02", lambda m: platz[int(m.group(1))], h).replace("\n", "<br>")
    return f'<div class="gb-text">{h}</div>'


def seite_ergebnis():
    k = projekt_waehlen()
    if not k:
        st.info("Bitte zuerst ein Projekt anlegen."); return
    e, p = pj.ergebnis(k), pj.projekt(k)
    if not e:
        kopf(p["stammdaten"].get("firma", k), "Noch kein Ergebnis"); st.page_link(SEITEN["treffen"], label="→ Erstes Treffen erfassen", icon="📝"); return
    pm = e.get("projektmanagement", {})
    sym, txt, _, _ = pj.ampel(k)
    kopf(f"{p['stammdaten'].get('firma', k)} – Antrag nach Treffen {pm.get('runde', len(pj.laeufe(k)))}", f"{sym} {txt} · Stand {pm.get('datum', '')}")
    if e.get("planung_aktualisiert"):
        st.caption(f"🔄 Zuletzt aktualisiert am {e['planung_aktualisiert'].replace('T', ' um ')} (Projektplanung bzw. Fassung des Beraters übernommen – ohne neuen Gesamtlauf).")
    ent = pj.entscheidungen(k)
    abschn = e.get("abschnitte", [])
    kandidaten = (pj.akte(k) or {}).get("kandidaten", [])
    offene = pm.get("offene_fragen", [])
    je = {a["id"]: abschnitt_punkte(a, kandidaten, offene) for a in abschn}
    alle_p = [p_ for a in abschn for p_ in je[a["id"]][0]]

    # ---- Weg zur Einreichung (was noch zu tun ist) ----
    vor = [x for x in alle_p if x["typ"] == "vorschlag"]; hin = [x for x in alle_p if x["typ"] == "hinweis"]
    qu = {x["kd"]["id"]: x["kd"] for x in alle_p if x["typ"] == "quelle" and x.get("kd")}
    v_ok = sum(1 for x in vor if ent["vorschlaege"].get(pj.schluessel(x["satz"]), {}).get("status", "offen") != "offen")
    h_ok = sum(1 for x in hin if ent["hinweise"].get(pj.schluessel(x["satz"])))
    q_ok = sum(1 for kid, kd in qu.items() if kd.get("status") == "freigegeben" or ent["quellen"].get(kid))
    woerter = sum(len(re.sub(r"\[OFFEN[^\]]*\]", " ", a.get("antragstext", "")).split()) for a in abschn)
    m = st.columns(5)
    m[0].metric("Antrag (Wörter)", f"{woerter:,}".replace(",", "."))
    m[1].metric("Vorschläge geklärt", f"{v_ok} / {len(vor)}", help="Türkis markierte Vorschläge des Co-Piloten – mit dem Kunden bestätigen, ändern oder ablehnen")
    m[2].metric("Quellen geprüft", f"{q_ok} / {len(qu)}", help="Im Antrag zitierte Literatur/Webquellen – vor der Einreichung kurz gegenlesen und freigeben")
    m[3].metric("Prüfhinweise erledigt", f"{h_ok} / {len(hin)}", help="Sätze, bei denen der Prüfcode etwas angemerkt hat – sie stehen im Antrag, bitte kurz ansehen")
    m[4].metric("Fragen an den Kunden", len(offene), help="Informationen, die nur der Kunde liefern kann – fürs nächste Treffen")
    with st.expander("ℹ️ Wie lese ich diese Seite?"):
        st.markdown("""Links steht der **Antrag**, Abschnitt für Abschnitt. Rechts daneben steht alles, was **Sie** in diesem Abschnitt tun müssen – mit Nummern, die im Text wieder auftauchen.

- <span style="background:#ccf3f3">&nbsp;Türkis&nbsp;</span> = **Vorschlag** des Co-Piloten (z. B. Prüfmethode, Vorgehen). Er steht im Antrag, muss aber vom Kunden bestätigt werden.
- <span style="border-bottom:2px solid #2563eb">Blau unterstrichen</span> = stützt sich auf eine **Quelle** (z. B. Studie eines Beratungshauses, Verbands, Instituts oder einer Behörde). Rechts sehen Sie die zitierte Stelle und den Link – kurz prüfen, dann freigeben.
- <span style="text-decoration:underline wavy #d97706">Orange gewellt</span> = **Prüfhinweis** des Prüfcodes. Der Satz bleibt stehen; bitte ansehen.
- <span style="background:#fff1a8">&nbsp;[OFFEN]&nbsp;</span> = Information, die nur der Kunde liefern kann → steht als Frage in der Fragenliste.
- <span style="border-bottom:1px dotted #0f766e">Fein unterstrichen</span> = belegt durch Unterlagen des Kunden (Mauszeiger zeigt, aus welcher Unterlage der Beleg stammt).

Ihre Entscheidungen werden sofort gespeichert und beim **nächsten Treffen** automatisch übernommen.""", unsafe_allow_html=True)

    sb = pj.steckbrief(k)
    if not (sb or {}).get("bestaetigt"):
        st.warning("**Projekt-Steckbrief noch nicht bestätigt.** Er legt fest, was genau das Projekt ist – der Co-Pilot darf es erklären, aber nicht verändern. Bitte im Reiter „Projekt-Steckbrief“ mit dem Kunden durchgehen und bestätigen.")
    t = st.tabs(["📄 Antrag prüfen", "🧭 Projekt-Steckbrief", f"❓ Fragen an den Kunden ({len(offene)})", "🗓 Nächstes Treffen", "⚖ Gutachter-Sicht", "📚 Weitere gefundene Quellen", "⬇ Dateien", "🕓 Verlauf"])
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
                  for a in abs_t:
                      w = len(re.sub(r"\[OFFEN[^\]]*\]", " ", a.get("antragstext", "")).split())
                      vb = a.get("vom_berater")
                      marke = (f"  <span class='gb-art'>{'🔄 an Planung angepasst' if 'Planung' in (vb.get('art') or '') else '✏️ vom Berater bearbeitet'}</span>" if vb else "")
                      st.markdown(f"##### {a['titel']}  <span class='gb-klein'>· {w} Wörter</span>{marke}", unsafe_allow_html=True)
                      st.markdown(antrag_html(a, je[a["id"]][0]), unsafe_allow_html=True)
          with rechts:
              with st.container(height=780, border=False):
                  st.markdown(f"#### Zu tun in {teile[wahl].split(' – ')[0]}")
                  if not punkte_t and not fragen_t:
                      st.success("Nichts zu tun – dieser Teil ist belegt.")
                  for pt in punkte_t:
                      h = pj.schluessel(pt["satz"])
                      kurz = " ".join(pt["satz"].split()[:16]) + (" …" if len(pt["satz"].split()) > 16 else "")
                      with st.container(border=True):
                          if pt["typ"] == "vorschlag":
                              st.markdown(f"<span class='nr nr-vorschlag'>{pt['nr']}</span> **Vorschlag – mit dem Kunden klären** <span class='gb-klein'>({pt['abschnitt']})</span><br><span class='gb-klein'>„{html.escape(kurz)}“</span>", unsafe_allow_html=True)
                              alt = ent["vorschlaege"].get(h, {})
                              opt = ["offen", "bestätigt", "geändert", "abgelehnt"]
                              wahl_v = st.radio("Entscheidung", opt, index=opt.index(alt.get("status", "offen")), horizontal=True, key="v_" + h, label_visibility="collapsed")
                              korr = st.text_input("Richtige Angabe des Kunden", value=alt.get("text", ""), key="vt_" + h, placeholder="Nur bei „geändert“") if wahl_v == "geändert" else alt.get("text", "")
                              if wahl_v != alt.get("status", "offen") or (korr or "") != alt.get("text", ""):
                                  ent["vorschlaege"][h] = {"satz": pt["satz"], "abschnitt": pt["abschnitt"], "status": wahl_v, "text": korr or ""}; pj.speichere_entscheidungen(k, ent)
                          elif pt["typ"] == "quelle":
                              kd = pt.get("kd")
                              st.markdown(f"<span class='nr nr-quelle'>{pt['nr']}</span> **Quelle – kurz gegenlesen** <span class='gb-klein'>({pt['abschnitt']})</span>", unsafe_allow_html=True)
                              st.markdown(f"<span class='gb-klein'>Zitierte Stelle:</span><br><i>„{html.escape(str(pt['x'].get('zitat', ''))[:400])}“</i>", unsafe_allow_html=True)
                              if kd:
                                  st.markdown(f"<span class='gb-klein'>🌐 [{html.escape(kd.get('titel', ''))}]({kd.get('link', '')}) – <b>{html.escape(kd.get('quelle', '') or '')}</b> {kd.get('jahr') or ''}<br>Art der Quelle: {html.escape(kd.get('kategorie') or 'Fachartikel')}" + (f"<br>🔎 <b>Nachrecherche</b> zu: „{html.escape(str(kd.get('zu_frage') or ''))}“" if kd.get('anfrage') == 'Nachrecherche' else '') + "</span>", unsafe_allow_html=True)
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
                          st.caption("Antwort beim nächsten Treffen auf der Seite „Treffen erfassen“ eintragen.")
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
            anzeige = [{"art": x.get("art"), "inhalt": x.get("inhalt"), "beleg": beleg_lesbar(x.get("beleg"), e.get("dokumente", []))[0]} for x in basis]
            df_sb = st.data_editor(pd.DataFrame(anzeige, columns=["art", "inhalt", "beleg"]), num_rows="dynamic", use_container_width=True, key="ed_steckbrief",
                                   column_config={"art": st.column_config.SelectboxColumn("Art", options=SB_ARTEN, required=True, width="small"),
                                                  "inhalt": st.column_config.TextColumn("Inhalt", width="large", required=True),
                                                  "beleg": st.column_config.TextColumn("Beleg", disabled=True, width="small")})
            punkte_sb = [{"art": r["art"], "inhalt": str(r["inhalt"]).strip(),
                          "beleg": basis[i]["beleg"] if isinstance(i, int) and i < len(basis) and str(r["inhalt"]).strip() == str(basis[i].get("inhalt")).strip()
                          else ("vom Berater angepasst" if isinstance(i, int) and i < len(basis) else "vom Berater ergänzt")}
                         for i, r in df_sb.iterrows() if r.get("art") and str(r.get("inhalt") or "").strip()]
            st.caption("Neue Zeile unten hinzufügen; Zeile markieren und Entf drücken zum Löschen. Ergänzte Punkte gelten als Angabe des Beraters.")
        else:
            punkte_sb = basis
            steckbrief_ansicht(basis, e.get("dokumente", []))
        c1, c2, c3 = st.columns([1, 1, 3])
        if c1.button("Entwurf speichern"):
            pj.speichere_steckbrief(k, punkte_sb, False); st.success("Gespeichert (noch nicht bestätigt)."); st.rerun()
        if c2.button("✓ Steckbrief bestätigen", type="primary"):
            pj.speichere_steckbrief(k, punkte_sb, True); st.success("Bestätigt – gilt ab dem nächsten Treffen als verbindliche Grundlage."); st.rerun()
        c3.caption(("✅ Bestätigt am " + sb["datum"]) if (sb or {}).get("bestaetigt") else "Noch nicht bestätigt.")
    with t[2]:
        if offene:
            df = pd.DataFrame([{"Nr.": q["id"], "Frage": q["frage"], "An": str(q.get("adressat", "")).replace("Kunde: ", ""), "Prio": q.get("prioritaet"),
                                "Abschnitte": ", ".join(q.get("abschnitte") or []), "Status": q.get("status"), "Antwort bis": q.get("antwort_bis") or "–"} for q in sorted(offene, key=lambda q: q.get("prioritaet", 3))])
            st.dataframe(df, hide_index=True, use_container_width=True)
        else:
            st.info("Keine offenen Fragen.")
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
                    c1, c2 = st.columns(2)
                    if m["an_mail"]:
                        c1.link_button("In Mailprogramm öffnen", pj.mailto(m["an_mail"], betreff, text))
                    c2.download_button("Als Text herunterladen", text, file_name=f"Fragen_{m['schluessel']}.txt", key="md_" + m["schluessel"])
            st.caption("Die Mails werden nicht automatisch versendet – der Berater prüft und schickt sie selbst. Antworten trägt er im nächsten Lauf unter „Treffen erfassen“ je Frage ein.")
    with t[3]:
        st.markdown("**Tagesordnung für das nächste Treffen**")
        for i, x in enumerate(pm.get("tagesordnung", [])):
            st.markdown(f"{i + 1}. {x}")
        if pm.get("aenderungen"):
            st.markdown("**Was sich seit dem letzten Treffen verändert hat**")
            st.dataframe(pd.DataFrame(pm["aenderungen"]).rename(columns={"was": "Kennzahl"}), hide_index=True)
        if len(pm.get("verlauf", [])) > 1:
            st.line_chart(pd.DataFrame([{"Treffen": r["nr"], "Wörter im Antrag": r["kennzahlen"]["woerter_antrag"], "offene Fragen": r["kennzahlen"]["fragen_offen"]} for r in pm["verlauf"]]).set_index("Treffen"))
        st.page_link(SEITEN["treffen"], label="→ Nächstes Treffen erfassen", icon="📝")
    with t[4]:
        ff = e.get("foerderfaehigkeit", {})
        st.markdown(f"**Förderfähigkeit (Einschätzung):** {ff.get('einschaetzung', '–')} – {ff.get('begruendung', '')}")
        if e.get("bewertung"):
            st.dataframe(pd.DataFrame(e["bewertung"]).rename(columns={"kriterium": "Bewertungskriterium", "note": "Bewertung", "begruendung": "Begründung"}), hide_index=True, use_container_width=True)
        st.markdown("**Wichtigste Einwände des Gutachter-Assistenten**")
        for x in e.get("einwaende", [])[:8]:
            st.markdown(f"- **{x['abschnitt_id']} · {x['kategorie']}:** {x['einwand']}  \n  → _{x.get('verbesserung', '')}_")
    with t[5]:
        zit = set(qu)
        rest = [kd for kd in kandidaten if kd["id"] not in zit and kd.get("status") != "freigegeben"]
        st.caption("Vom Co-Piloten gefunden und geprüft (das Zitat steht wörtlich auf der Seite), aber im Antrag NICHT verwendet. Zum Stöbern – wenn etwas passt, beim nächsten Treffen unter „Selbst recherchierte Quellen“ eintragen.")
        for kd in rest:
            txt_ = kd.get("zitat_geprueft") or kd.get("abstract") or ""
            with st.expander(f"🌐 {kd.get('titel', '')[:100]} – {kd.get('quelle', '')} ({kd.get('kategorie') or 'Fachartikel'})"):
                st.markdown(f"[Original öffnen]({kd.get('link', '')}) · {html.escape(kd.get('quelle', '') or '')}")
                st.write(txt_[:1200] or "Keine Zusammenfassung verfügbar.")
    with t[6]:
        lo = pj.lauf_ordner(k)
        st.caption("Der Antrag enthält Belege, Quellen und Prüfhinweise als Kommentare am Rand. Der Beraterbericht fasst Projektstand, Fragen und Tagesordnung zusammen.")
        for datei, label_ in (("Antragsentwurf_Demo.docx", "Antrag (Word, mit Kommentaren)"), ("Beraterbericht.docx", "Beraterbericht (Word)"), ("projektakte.json", "Projektakte (Sicherung)")):
            if (lo / datei).exists():
                st.download_button(label_, (lo / datei).read_bytes(), file_name=datei, key="dl_" + datei)
    with t[7]:
        st.caption("Prüfpfad: Was in jedem Treffen eingegeben und entschieden wurde und was daraus im Antrag wurde. Grundlage sind die gespeicherten Eingaben je Lauf.")
        for v in reversed(pj.verlauf(k)):
            with st.expander(f"Treffen {v['nr']} · {v['datum']} · Antrag {v['woerter']} Wörter · {v['offen'] if v['offen'] is not None else '–'} offene Stellen", expanded=v is pj.verlauf(k)[-1]):
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("**Eingegeben**")
                    if v["notizen"].strip(): st.markdown("*Gesprächsnotizen*"); st.text(v["notizen"])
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
    st.caption(f"Gehaltskosten je Person bis {eur(gr.get('gehalt_deckel_eur'))} pro Jahr ({rw['personal']['fundstelle']}). Spielraum bis zu den Grenzen ist eine Information, kein Budgetziel.")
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
        u["beschaeftigte"] = c[0].number_input("Beschäftigte (eigene)", 0, 100000, zahl0(u.get("beschaeftigte"))) or None
        u["beschaeftigte_inkl_verbund"] = c[1].number_input("Beschäftigte inkl. Verbund/Partner", 0, 100000, zahl0(u.get("beschaeftigte_inkl_verbund"))) or None
        u["umsatz_eur"] = c[0].number_input("Jahresumsatz €", 0, 10**10, zahl0(u.get("umsatz_eur")), step=100000) or None
        u["bilanzsumme_eur"] = c[1].number_input("Jahresbilanzsumme €", 0, 10**10, zahl0(u.get("bilanzsumme_eur")), step=100000) or None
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
        c = st.columns(2)
        pr["projektstart"] = (lambda d: d.isoformat() if d else None)(c[0].date_input("Projektstart", value=dt.date.fromisoformat(pr["projektstart"]) if pr.get("projektstart") else None, format="DD.MM.YYYY"))
        lz_regel = json.loads((pj.N8N / "knowledge" / "program" / "zim_foerderregeln.json").read_text(encoding="utf-8"))["regelwerke"][0].get("max_laufzeit_monate") or {}
        lz_max = int(lz_regel.get("wert") or 60)
        pr["laufzeit_monate"] = c[1].number_input("Laufzeit (Monate)", 1, lz_max, min(lz_max, int(pr.get("laufzeit_monate") or 24)),
                                                  help=(f"Höchstens {lz_max} Monate – {lz_regel.get('fundstelle', '')}" if lz_regel.get("wert") else "Die ZIM-Richtlinie nennt keine Höchstlaufzeit – Grenze in zim_foerderregeln.json festlegen."))
        n_mon = max([int(pr["laufzeit_monate"])] + [int(a.get("ende_monat") or 0) for a in pl.get("arbeitspakete", [])])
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
            dfp = pd.DataFrame(pl.get("personal") or [], columns=["id", "rolle", "jahresgehalt_eur", "ag_beitraege_eur", "status", "verfuegbarkeit_pm_pro_monat", "produktive_jahresstunden", "ist_geschaeftsfuehrung"])
            dfp = st.data_editor(dfp, num_rows="dynamic", use_container_width=True, key="ed_personal", column_config={
                "id": "Kürzel (z. B. P1)", "rolle": "Rolle / Funktion", "jahresgehalt_eur": st.column_config.NumberColumn("Bruttogehalt €/Jahr"),
                "ag_beitraege_eur": st.column_config.NumberColumn("AG-Anteile €/Jahr"), "status": st.column_config.SelectboxColumn("Status", options=STATUS),
                "verfuegbarkeit_pm_pro_monat": st.column_config.NumberColumn("Verfügbar PM/Monat", min_value=0.0, max_value=1.0, step=0.1),
                "produktive_jahresstunden": st.column_config.NumberColumn("Prod. Stunden/Jahr"), "ist_geschaeftsfuehrung": st.column_config.CheckboxColumn("GF/Inhaber")})
            st.markdown("**Wer arbeitet wie viel in welchem Arbeitspaket?**")
            einsatz = [{"ap": a["id"], "person": z["person"], "pm": z["pm"]} for a in pl.get("arbeitspakete", []) for z in a.get("personal", [])]
            dfe = st.data_editor(pd.DataFrame(einsatz, columns=["ap", "person", "pm"]), num_rows="dynamic", use_container_width=True, key="ed_einsatz",
                                 column_config={"ap": "AP", "person": "Person (Kürzel)", "pm": st.column_config.NumberColumn("Personenmonate", min_value=0.0, step=0.5)})
        with st.expander("💶 Sach- und Fremdkosten"):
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
        txt, aend = "", []
        try:
            if pj.laeufe(k) and pj.planung_aendert_arbeitsplan(alt_pl, neu_pl):
                with st.spinner("Der Arbeitsplan hat sich geändert – der Text von Teil C wird angepasst (ca. 30–60 Sekunden) …"):
                    aend = pj.teil_c_an_planung(k, alt_pl)
            with st.spinner("Antrag und Word-Dateien werden aktualisiert …"):
                nr = pj.antrag_aktualisieren(k)
            txt = (f"Gespeichert. Antrag nach Treffen {nr} ist auf dem neuen Stand – Tabellen, Kosten, Prüfungen"
                   + (" und der Text von Teil C (" + "; ".join(aend[:4]) + ")" if aend else "") + ". Die Word-Dateien sind aktualisiert.") if nr                 else "Gespeichert. (Noch kein Antrag vorhanden – die Planung fließt in den ersten Lauf ein.)"
        except Exception as ex:  # noqa: BLE001
            txt = f"Gespeichert, aber der Antrag konnte nicht vollständig aktualisiert werden: {ex}"
        st.session_state["_sync_meldung"], st.session_state["_sync_text"] = True, txt
        st.rerun()


SEITEN = {
    "projekte": st.Page(seite_projekte, title="Projekte", icon="🗂", default=True, url_path="projekte"),
    "treffen": st.Page(seite_treffen, title="Treffen erfassen", icon="📝", url_path="treffen"),
    "ergebnis": st.Page(seite_ergebnis, title="Ergebnis prüfen", icon="✅", url_path="ergebnis"),
    "planung": st.Page(seite_planung, title="Projektplanung", icon="📊", url_path="planung"),
}
st.sidebar.markdown("### 🔎 Glasbox\n**ZIM-Co-Pilot** · Berater")
nav = st.navigation(list(SEITEN.values()))
nav.run()
