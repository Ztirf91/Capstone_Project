"""Glasbox · ZIM-Co-Pilot – Oberfläche für den Berater (lokal).

Start:  streamlit run n8n/app/berater_app.py
Nutzt dieselbe Pipeline wie n8n (workflow.json über run_copilot.py). Projektdaten liegen lokal in n8n/app_daten/ (nicht im Repository).
"""
import html
import json
import re
import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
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
</style>""", unsafe_allow_html=True)

STATUS = ["bestätigt", "Schätzung Kunde", "Benchmark", "offen"]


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
        c = st.columns([4, 1, 5, 1, 4, 1, 4])
        c[0].markdown('<div class="gb-schritt"><b>1 · Treffen erfassen</b><br>Sie tragen ein, was Sie vom Kunden haben: Gesprächsnotizen, Antworten auf offene Fragen, Unterlagen, Projektplanung.</div>', unsafe_allow_html=True)
        c[1].markdown('<div class="gb-pfeil">→</div>', unsafe_allow_html=True)
        c[2].markdown('<div class="gb-schritt"><b>2 · Co-Pilot schreibt (ca. 25 Min.)</b><br>Analyse → Websuche nach Studien (Beratungshäuser, Verbände, Institute, Behörden), jedes Zitat vom Code geprüft → <b>Fachexperte</b> schreibt Technik und Arbeitsplan → <b>Marktanalyst</b> schreibt das Markteinführungskonzept → <b>Gutachter</b> prüft wie die Bewertung → Überarbeitung → <b>Prüfcode</b> streicht alles Erfundene.</div>', unsafe_allow_html=True)
        c[3].markdown('<div class="gb-pfeil">→</div>', unsafe_allow_html=True)
        c[4].markdown('<div class="gb-schritt"><b>3 · Sie prüfen</b><br>Antrag lesen. Rechts daneben: Vorschläge mit dem Kunden klären, zitierte Quellen gegenlesen, Prüfhinweise abhaken.</div>', unsafe_allow_html=True)
        c[5].markdown('<div class="gb-pfeil">→</div>', unsafe_allow_html=True)
        c[6].markdown('<div class="gb-schritt"><b>4 · Nächstes Treffen</b><br>Fragen an den Kunden und Tagesordnung liegen bereit. Antworten eintragen – der Antrag wächst. Bis er einreichungsreif ist.</div>', unsafe_allow_html=True)
        st.markdown("""**Worauf Sie sich verlassen können:** Der Co-Pilot erfindet keine Fakten über das Unternehmen, keine Zahlen und keine Quellen – und er verändert das Projekt nicht.
Fachliche Erklärungen und Argumentation schreibt er selbst; Pläne, die ein Antrag braucht (z. B. eine Prüfmethode), schlägt er vor und markiert sie zur Bestätigung durch den Kunden.
Jede zitierte Quelle hat er selbst abgerufen und geprüft. Vor der Einreichung entscheiden immer Sie.""")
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
            st.markdown(f"""<div class="gb-karte"><h4>{sym} {html.escape(p['stammdaten'].get('firma', k))}</h4>
<div class="gb-klein">{html.escape(p['stammdaten'].get('standort', '') or '')} · Frist: {html.escape(str(p.get('abgabefrist') or '–'))} ({html.escape(txt)})</div>
<div style="margin-top:8px">Treffen: <b>{len(pj.laeufe(k))}</b> · Antrag: <b>{woerter}</b> Wörter · offene Fragen: <b>{offen if offen is not None else '–'}</b></div>
<div class="gb-klein">{html.escape(p.get('hinweis', ''))}</div></div>""", unsafe_allow_html=True)
            if st.button("Öffnen", key="oeffnen_" + k, use_container_width=True):
                st.session_state["projekt"] = k; st.switch_page(SEITEN["ergebnis"])
    st.divider()
    with st.expander("➕ Neues Projekt anlegen"):
        with st.form("neu"):
            c1, c2 = st.columns(2)
            firma = c1.text_input("Firma *"); standort = c2.text_input("Standort")
            besch = c1.number_input("Beschäftigte (inkl. verbundener Unternehmen)", 0, 100000, 0)
            frist = c2.date_input("Abgabefrist / Zieltermin", value=None)
            antrag = c1.date_input("Geplantes Antragsdatum", value=None); start = c2.date_input("Geplanter Projektstart", value=None)
            lz = c1.number_input("Laufzeit (Monate)", 0, 60, 24)
            if st.form_submit_button("Anlegen", type="primary") and firma.strip():
                sd = {"firma": firma.strip(), "standort": standort, "beschaeftigte": besch or None, "laufzeit_monate": lz or None,
                      "antragsdatum": antrag.isoformat() if antrag else None, "projektstart": start.isoformat() if start else None}
                k = pj.neues_projekt({x: y for x, y in sd.items() if y not in (None, "")}, frist.isoformat() if frist else None)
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
    m[0].metric("Antrag", f"{woerter:,} Wörter".replace(",", "."))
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
    t = st.tabs(["📄 Antrag prüfen", "🧭 Projekt-Steckbrief", f"❓ Fragen an den Kunden ({len(offene)})", "🗓 Nächstes Treffen", "⚖ Gutachter-Sicht", "📚 Weitere gefundene Quellen", "⬇ Dateien"])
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
        links, rechts = st.columns([3, 2], gap="large")
        with links:
            with st.container(height=780, border=False):
                if wahl == "C" and pj.planung(k):
                    g = grafik.gantt(pj.planung(k))
                    if g is not None:
                        st.markdown("##### Zeitplan der Arbeitspakete")
                        st.altair_chart(g, use_container_width=True)
                for a in abs_t:
                    w = len(re.sub(r"\[OFFEN[^\]]*\]", " ", a.get("antragstext", "")).split())
                    st.markdown(f"##### {a['titel']}  <span class='gb-klein'>· {w} Wörter</span>", unsafe_allow_html=True)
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
                                st.markdown(f"<span class='gb-klein'>🌐 [{html.escape(kd.get('titel', ''))}]({kd.get('link', '')}) – <b>{html.escape(kd.get('quelle', '') or '')}</b> {kd.get('jahr') or ''}<br>Art der Quelle: {html.escape(kd.get('kategorie') or 'Fachartikel')}</span>", unsafe_allow_html=True)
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
    with t[1]:
        st.markdown("""**Der Projekt-Steckbrief beschreibt genau das Projekt des Kunden** – Ziel, Zielwerte, technischer Ansatz, Arbeitspakete, Anwendung. Er ist die Messlatte für den ganzen Antrag: Der Co-Pilot darf alles erklären und ausformulieren, aber kein neues Ziel, kein anderes Verfahren und keinen anderen Zielwert einführen.
Gehen Sie ihn mit dem Kunden durch, korrigieren oder ergänzen Sie Punkte und bestätigen Sie ihn. Ab dem nächsten Treffen ist der bestätigte Steckbrief verbindlich.""")
        basis = (sb or {}).get("punkte") or [{"art": x.get("art"), "inhalt": x.get("inhalt"), "beleg": f"{x.get('quelle_name') or x.get('quelle_dok')}: „{x.get('zitat', '')}“"} for x in e.get("steckbrief", [])]
        df_sb = st.data_editor(pd.DataFrame(basis, columns=["art", "inhalt", "beleg"]), num_rows="dynamic", use_container_width=True, key="ed_steckbrief",
                               column_config={"art": st.column_config.SelectboxColumn("Art", options=["Ausgangslage", "Ziel", "Zielwert", "Ansatz", "Tätigkeit", "Anwendung", "Abgrenzung"], required=True),
                                              "inhalt": st.column_config.TextColumn("Inhalt", width="large", required=True), "beleg": st.column_config.TextColumn("Beleg (aus den Unterlagen)", disabled=True)})
        punkte_sb = [{"art": r["art"], "inhalt": str(r["inhalt"]).strip(), "beleg": r.get("beleg") if isinstance(r.get("beleg"), str) else "vom Berater ergänzt"} for r in df_sb.to_dict("records") if r.get("art") and str(r.get("inhalt") or "").strip()]
        c1, c2, c3 = st.columns([1, 1, 3])
        if c1.button("Entwurf speichern"):
            pj.speichere_steckbrief(k, punkte_sb, False); st.success("Gespeichert (noch nicht bestätigt)."); st.rerun()
        if c2.button("✓ Steckbrief bestätigen", type="primary"):
            pj.speichere_steckbrief(k, punkte_sb, True); st.success("Bestätigt – gilt ab dem nächsten Treffen als verbindliche Grundlage."); st.rerun()
        c3.caption(("✅ Bestätigt am " + sb["datum"]) if (sb or {}).get("bestaetigt") else "Noch nicht bestätigt. Ergänzte Punkte gelten als Angabe des Beraters.")
    with t[2]:
        if offene:
            df = pd.DataFrame([{"Nr.": q["id"], "Frage": q["frage"], "An": str(q.get("adressat", "")).replace("Kunde: ", ""), "Prio": q.get("prioritaet"),
                                "Abschnitte": ", ".join(q.get("abschnitte") or []), "Status": q.get("status"), "Antwort bis": q.get("antwort_bis") or "–"} for q in sorted(offene, key=lambda q: q.get("prioritaet", 3))])
            st.dataframe(df, hide_index=True, use_container_width=True)
            mail = "Guten Tag,\n\nfür den Förderantrag benötigen wir noch folgende Angaben:\n\n" + "\n".join(f"{i + 1}. {q['frage']}" for i, q in enumerate(sorted(offene, key=lambda q: q.get('prioritaet', 3)))) + "\n\nVielen Dank!"
            st.download_button("Fragen als E-Mail-Text herunterladen", mail, file_name="Fragen_an_Kunden.txt")
        else:
            st.info("Keine offenen Fragen.")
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


def foerdermodell(pl, r):
    """Was ist bei ZIM möglich – je nach Größe, Alter, Standort – und was heißt das für dieses Projekt (nur Regeln aus der Richtlinie)."""
    regeln = json.loads((pj.N8N / "knowledge" / "program" / "zim_foerderregeln.json").read_text(encoding="utf-8"))
    rw = next((x for x in regeln["regelwerke"] if x["id"] == (r.get("regelwerk") or "RL2025")), regeln["regelwerke"][0])
    fs, kk, ein = rw["foerdersaetze_einzelprojekt"], (r.get("kosten") or {}), (r.get("einstufung") or {})
    eur = lambda v: "–" if v is None else f"{v:,.0f} €".replace(",", ".")
    zf = (kk.get("potenziell") or {}).get("zf_gedeckelt") or 0
    st.markdown(f"##### Was ZIM für ein Einzelprojekt zulässt  <span class='gb-klein'>({rw['id']}, Fundstellen in Klammern)</span>", unsafe_allow_html=True)
    zeilen = [("kleines Unternehmen in GRW-Fördergebiet", "klein_grw", "< 50 Beschäftigte, Standort im GRW-Gebiet"),
              ("kleines junges Unternehmen", "klein_jung", "< 50 Beschäftigte, Gründung ≤ 10 Jahre"),
              ("kleines Unternehmen", "klein", "< 50 Beschäftigte und Umsatz oder Bilanzsumme ≤ 10 Mio. €"),
              ("mittleres Unternehmen", "mittel", "< 250 Beschäftigte und Umsatz ≤ 50 Mio. € oder Bilanzsumme ≤ 43 Mio. €"),
              ("weiteres mittelständisches Unternehmen", "nach_3_1_1_b", "< 500 Beschäftigte inkl. verbundener Unternehmen")]
    aktuell = ein.get("klasse")
    def marke(s):
        if aktuell == "klein" and s.startswith("klein"):
            if fs[s] == ein.get("foerdersatz"):
                return "◀ dieses Projekt"
            return "möglich (GRW klären)" if ein.get("foerdersatz_moeglich_bis") == fs[s] else ""
        return "◀ dieses Projekt" if s == aktuell else ""
    tab = pd.DataFrame([{"Unternehmen": n, "Voraussetzung": v, "Fördersatz": f"{int(fs[s] * 100)} %", "Zuwendung für dieses Projekt": eur(zf * fs[s]), "Einordnung": marke(s)} for n, s, v in zeilen])
    st.dataframe(tab, hide_index=True, use_container_width=True)
    st.caption(f"Fördersätze nach {fs['fundstelle']}. Zuwendung = zuwendungsfähige Kosten ({eur(zf)}) × Fördersatz. Einstufung dieses Projekts: {aktuell or 'unklar'} ({ein.get('status', '')}) – "
               + "; ".join(ein.get("gruende", [])) + (" · offen: " + "; ".join(ein.get("offen", [])) if ein.get("offen") else ""))
    st.markdown("##### Grenzen der Richtlinie – wie weit dieses Projekt sie nutzt")
    gr = kk.get("grenzen") or {}
    pot = kk.get("potenziell") or {}
    pk = pot.get("personalkosten") or 0
    def balken(titel, wert, grenze, fund):
        if not grenze:
            return
        anteil = min(1.0, (wert or 0) / grenze)
        c1, c2 = st.columns([2, 3])
        c1.markdown(f"**{titel}**<br><span class='gb-klein'>{eur(wert)} von max. {eur(grenze)} ({fund})</span>", unsafe_allow_html=True)
        c2.progress(anteil, text=f"{anteil * 100:.0f} %" + (" – über der Grenze, Überschuss nicht zuwendungsfähig" if (wert or 0) > grenze else ""))
    balken("Zuwendungsfähige Kosten", pot.get("summe_zf"), gr.get("max_kosten_eur"), rw["max_zuwendungsfaehige_kosten_eur"]["fundstelle"])
    balken("Aufträge an Dritte", pot.get("auftraege"), (gr.get("auftraege_quote") or 0) * pk, rw["auftraege"]["fundstelle"] + ", 35 % der Personalkosten")
    balken("Übrige Kosten (Material, Geräte, Reisen)", pot.get("uebrige"), (gr.get("uebrige_quote") or 0) * pk, rw["uebrige_kosten"]["fundstelle"] + ", bis 100 % der Personalkosten")
    st.caption(f"Gehaltskosten werden je Person bis {eur(gr.get('gehalt_deckel_eur'))} pro Jahr berücksichtigt ({rw['personal']['fundstelle']}). "
               "Spielraum bis zu den Grenzen ist eine Information, kein Budgetziel – Kosten nur mit betrieblicher Begründung und Zustimmung des Kunden ändern.")
    st.markdown("##### Voraussetzungen und Ausschlussgründe")
    befunde = {p["text"][:60]: p for p in r.get("pruefungen", [])}
    punkte = [("Antragsberechtigt (< 500 Beschäftigte inkl. verbundener Unternehmen, Betriebsstätte in Deutschland)", rw["antragsberechtigt"]["fundstelle"], aktuell not in (None, "nicht_antragsberechtigt")),
              ("Projektbeginn erst nach bestätigtem Antragseingang", "Nr. 4.5.2 b", not any("Antragsdatum" in p["text"] and p["schwere"] == "fehler" for p in r.get("pruefungen", []))),
              ("Keine Förderung derselben Arbeiten aus anderen Programmen", "Nr. 4.5.2 a", not any("4.5.2 a" in (p.get("fundstelle") or "") and p["schwere"] in ("fehler", "warnung") for p in r.get("pruefungen", []))),
              ("Höchstens 2 ZIM-Bewilligungen in 12 Monaten", rw["max_bewilligungen_12_monate"]["fundstelle"], not any("Bewilligungen" in p["text"] and p["schwere"] == "fehler" for p in r.get("pruefungen", []))),
              ("KMU-Erklärung (inkl. verbundener/Partnerunternehmen) geprüft", "Nr. 6.1.1 a", ein.get("status") == "bestätigt"),
              ("Finanzierung des Eigenanteils nachgewiesen", "Nr. 6.1.1 d", bool((pl.get("finanzierung") or {}).get("nachweis_vorhanden")))]
    for text_, fund, ok in punkte:
        st.markdown(f"{'✅' if ok else '⚠️'} {text_} <span class='gb-klein'>({fund})</span>", unsafe_allow_html=True)


# =====================================================================================
def planung_leer(p):
    sd = p.get("stammdaten", {})
    return {"hinweis": "", "projekt": {"antragsdatum": sd.get("antragsdatum"), "projektstart": sd.get("projektstart"), "laufzeit_monate": sd.get("laufzeit_monate")},
            "unternehmen": {"beschaeftigte": sd.get("beschaeftigte")}, "personal": [], "arbeitspakete": [], "andere_foerderungen": [], "finanzierung": {}}


def seite_planung():
    k = projekt_waehlen()
    if not k:
        st.info("Bitte zuerst ein Projekt anlegen."); return
    p = pj.projekt(k)
    kopf(f"Projektplanung – {p['stammdaten'].get('firma', k)}", "Arbeitspakete, Personal, Kosten – Förderung wird sofort berechnet (ohne KI)")
    pl = pj.planung(k) or planung_leer(p)
    u, pr, fin = pl.setdefault("unternehmen", {}), pl.setdefault("projekt", {}), pl.setdefault("finanzierung", {})
    t = st.tabs(["📅 Zeitplan", "🏛 Fördermodell (ZIM)", "🏢 Unternehmen & Projekt", "👥 Personal", "🧩 Arbeitspakete", "⏱ Personaleinsatz", "💶 Kosten", "🏦 Finanzierung"])
    with t[0]:
        if not pl.get("arbeitspakete"):
            st.info("Noch keine Arbeitspakete – im Reiter „Arbeitspakete“ anlegen und speichern.")
        else:
            st.markdown("##### Arbeitspakete und Meilensteine")
            g = grafik.gantt(pl)
            if g is not None:
                st.altair_chart(g, use_container_width=True)
            st.markdown("##### Auslastung je Person und Monat")
            ag = grafik.auslastung(pl)
            if ag is not None:
                st.altair_chart(ag, use_container_width=True)
                st.caption("Personenmonate gleichmäßig über die Monate des Arbeitspakets verteilt. Rot = mehr verplant, als die Person verfügbar ist.")
            uebersicht = [{"AP": a["id"], "Titel": a.get("titel"), "Zeitraum": f"M{a.get('start_monat')}–M{a.get('ende_monat')}", "PM": sum(float(z.get("pm") or 0) for z in a.get("personal", [])),
                           "Meilensteine": "; ".join(f"M{m['monat']}: {m['text']}" for m in a.get("meilensteine", [])), "Freigabe": a.get("freigabe")} for a in pl.get("arbeitspakete", [])]
            st.dataframe(pd.DataFrame(uebersicht), hide_index=True, use_container_width=True)
    with t[1]:
        if not pj.planung(k):
            st.info("Erst eine Planung speichern – dann rechnet das Fördermodell.")
        else:
            try:
                foerdermodell(pj.planung(k), pj.rechne_planung(pj.planung(k), p.get("stammdaten", {})))
            except Exception as ex:
                st.error(f"Fördermodell nicht berechenbar: {ex}")

    with t[2]:
        c = st.columns(3)
        pr["antragsdatum"] = c[0].text_input("Antragsdatum (JJJJ-MM-TT)", pr.get("antragsdatum") or "")
        pr["projektstart"] = c[1].text_input("Projektstart (JJJJ-MM-TT)", pr.get("projektstart") or "")
        pr["laufzeit_monate"] = c[2].number_input("Laufzeit (Monate)", 0, 60, int(pr.get("laufzeit_monate") or 24))
        u["beschaeftigte"] = c[0].number_input("Beschäftigte (eigene)", 0, 100000, int(u.get("beschaeftigte") or 0))
        u["beschaeftigte_inkl_verbund"] = c[1].number_input("Beschäftigte inkl. Verbund (0 = unbekannt)", 0, 100000, int(u.get("beschaeftigte_inkl_verbund") or 0)) or None
        u["umsatz_eur"] = c[2].number_input("Jahresumsatz (€, 0 = unbekannt)", 0, 10**10, int(u.get("umsatz_eur") or 0), step=100000) or None
        u["bilanzsumme_eur"] = c[0].number_input("Bilanzsumme (€, 0 = unbekannt)", 0, 10**10, int(u.get("bilanzsumme_eur") or 0), step=100000) or None
        u["gruendungsdatum"] = c[1].text_input("Gründungsdatum (JJJJ-MM-TT)", u.get("gruendungsdatum") or "") or None
        grw = c[2].selectbox("Standort in GRW-Fördergebiet?", ["unbekannt", "ja", "nein"], index={None: 0, True: 1, False: 2}.get(u.get("grw_region"), 0))
        u["grw_region"] = {"unbekannt": None, "ja": True, "nein": False}[grw]
        u["kmu_erklaerung_geprueft"] = st.checkbox("KMU-Erklärung durch Berater geprüft", value=bool(u.get("kmu_erklaerung_geprueft")))
    with t[3]:
        dfp = pd.DataFrame(pl.get("personal") or [], columns=["id", "rolle", "jahresgehalt_eur", "ag_beitraege_eur", "status", "verfuegbarkeit_pm_pro_monat", "produktive_jahresstunden", "ist_geschaeftsfuehrung"])
        dfp = st.data_editor(dfp, num_rows="dynamic", use_container_width=True, key="ed_personal", column_config={
            "id": "Kürzel (z. B. P1)", "rolle": "Rolle / Funktion", "jahresgehalt_eur": st.column_config.NumberColumn("Bruttogehalt €/Jahr"),
            "ag_beitraege_eur": st.column_config.NumberColumn("AG-Anteile €/Jahr"), "status": st.column_config.SelectboxColumn("Status", options=STATUS),
            "verfuegbarkeit_pm_pro_monat": st.column_config.NumberColumn("Verfügbar PM/Monat", min_value=0.0, max_value=1.0, step=0.1),
            "produktive_jahresstunden": st.column_config.NumberColumn("Prod. Stunden/Jahr"), "ist_geschaeftsfuehrung": st.column_config.CheckboxColumn("GF/Inhaber")})
    with t[4]:
        aps = [{"id": a["id"], "titel": a.get("titel"), "start_monat": a.get("start_monat"), "ende_monat": a.get("ende_monat"), "ziel": a.get("ziel"),
                "taetigkeiten": "; ".join(a.get("taetigkeiten", [])), "meilensteine": "; ".join(f"M{m['monat']}: {m['text']}" for m in a.get("meilensteine", [])),
                "freigabe": a.get("freigabe", "offen")} for a in pl.get("arbeitspakete", [])]
        dfa = st.data_editor(pd.DataFrame(aps, columns=["id", "titel", "start_monat", "ende_monat", "ziel", "taetigkeiten", "meilensteine", "freigabe"]), num_rows="dynamic", use_container_width=True, key="ed_ap",
                             column_config={"id": "AP", "titel": "Titel", "start_monat": st.column_config.NumberColumn("Start (Monat)", min_value=1), "ende_monat": st.column_config.NumberColumn("Ende (Monat)", min_value=1),
                                            "ziel": "Technisches Ziel", "taetigkeiten": "Tätigkeiten (mit ; trennen)", "meilensteine": "Meilensteine (M8: Text; …)",
                                            "freigabe": st.column_config.SelectboxColumn("Freigabe", options=["offen", "Kunde bestätigt", "Berater freigegeben"])})
    with t[5]:
        einsatz = [{"ap": a["id"], "person": z["person"], "pm": z["pm"]} for a in pl.get("arbeitspakete", []) for z in a.get("personal", [])]
        dfe = st.data_editor(pd.DataFrame(einsatz, columns=["ap", "person", "pm"]), num_rows="dynamic", use_container_width=True, key="ed_einsatz",
                             column_config={"ap": "AP", "person": "Person (Kürzel)", "pm": st.column_config.NumberColumn("Personenmonate", min_value=0.0, step=0.5)})
    with t[6]:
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
        st.caption("Geräte: entweder Betrag eintragen oder Anschaffung, Nutzungsdauer, Nutzung im Projekt und Anteil – dann wird die anteilige Abschreibung gerechnet (vorläufig).")
    with t[7]:
        c = st.columns(3)
        for i, (feld, name) in enumerate((("eigenmittel_eur", "Eigenmittel €"), ("gesellschafterdarlehen_eur", "Gesellschafterdarlehen €"), ("bankdarlehen_eur", "Bankdarlehen €"))):
            fin[feld] = c[i].number_input(name, 0, 10**9, int(fin.get(feld) or 0), step=10000) or None
        fin["nachweis_vorhanden"] = st.checkbox("Nachweis zu Bonität/Finanzierung liegt vor", value=bool(fin.get("nachweis_vorhanden")))
        dff = st.data_editor(pd.DataFrame(pl.get("andere_foerderungen") or [], columns=["programm", "typ", "gegenstand", "status", "bezug_projekt"]), num_rows="dynamic", use_container_width=True, key="ed_foerd",
                             column_config={"programm": "Andere Förderung", "typ": "Art (Zuschuss/Kredit …)", "gegenstand": "Gegenstand", "status": "Status",
                                            "bezug_projekt": st.column_config.SelectboxColumn("Überschneidung mit ZIM-Projekt", options=["gleich", "teilweise", "nein"])})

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
            aps_neu.append({"id": r["id"], "titel": r.get("titel") or "", "start_monat": zahl(r.get("start_monat")), "ende_monat": zahl(r.get("ende_monat")), "ziel": r.get("ziel") or "",
                            "taetigkeiten": [x.strip() for x in str(r.get("taetigkeiten") or "").split(";") if x.strip()], "meilensteine": ms, "freigabe": r.get("freigabe") or "offen",
                            "personal": [{"person": z["person"], "pm": zahl(z["pm"])} for z in dfe.to_dict("records") if z.get("ap") == r["id"] and z.get("person")],
                            "kosten": [kosten_zeile(z) for z in dfk.to_dict("records") if z.get("ap") == r["id"] and z.get("bezeichnung")]})
        neu["arbeitspakete"] = aps_neu
        neu["andere_foerderungen"] = [r for r in dff.to_dict("records") if r.get("programm")]
        return neu

    if st.button("Speichern und Förderung berechnen", type="primary"):
        pl = bauen(); pj.speichere_planung(k, pl); st.session_state["planung_ok"] = True
    if pj.planung(k):
        try:
            r = pj.rechne_planung(pj.planung(k), p.get("stammdaten", {}))
            kk = r.get("kosten") or {}
            if kk:
                c = st.columns(4)
                eur = lambda v: "–" if v is None else f"{v:,.0f} €".replace(",", ".")
                c[0].metric("Geplante Kosten", eur(kk.get("geplant_gesamt_eur")))
                c[1].metric("Zuwendungsfähig", eur(kk.get("potenziell", {}).get("zf_gedeckelt")), help="potenziell: bestätigte Werte + Kundenschätzungen")
                c[2].metric("Zuwendung", eur(kk.get("zuwendung_eur")), help=f"Fördersatz {kk.get('foerdersatz')}")
                if kk.get("zuwendung_bis_eur"):
                    c[2].caption(f"bis {eur(kk['zuwendung_bis_eur'])}, falls GRW-Gebiet oder jung (Fördersatz bis {int(kk.get('foerdersatz_moeglich_bis', 0) * 100)} %)")
                c[3].metric("Eigenanteil", eur(kk.get("eigenanteil_eur")))
                if r.get("jahresplan"):
                    jp = pd.DataFrame(r["jahresplan"]); jp = jp.apply(lambda s: s.map(lambda v: f"{v:,.0f}".replace(",", ".") if isinstance(v, (int, float)) and s.name != "jahr" else v))
                    st.dataframe(jp.rename(columns={"jahr": "Jahr", "personal_eur": "Personal €", "auftraege_eur": "Aufträge €", "uebrige_eur": "Übrige €",
                                                                               "geplant_eur": "Geplant €", "zuwendungsfaehig_eur": "Zuwendungsfähig €", "zuwendung_eur": "Zuwendung €", "eigenanteil_eur": "Eigenanteil €"}), hide_index=True)
            z = r.get("zaehler", {})
            st.markdown(f"**Prüfung der Planung:** {r.get('status', {}).get('einreichung', '')} – {z.get('fehler', 0)} Fehler, {z.get('warnung', 0)} Warnungen, {z.get('offen', 0)} offene Punkte")
            for x in sorted(r.get("pruefungen", []), key=lambda x: ["fehler", "warnung", "offen", "info"].index(x["schwere"])):
                if x["schwere"] != "info":
                    st.markdown(f"{ {'fehler': '⛔', 'warnung': '⚠️', 'offen': '◻️'}[x['schwere']] } {x['text']} <span class='gb-klein'>{x.get('fundstelle', '')}</span>", unsafe_allow_html=True)
        except Exception as ex:
            st.error(f"Berechnung nicht möglich: {ex}")


SEITEN = {
    "projekte": st.Page(seite_projekte, title="Projekte", icon="🗂", default=True, url_path="projekte"),
    "treffen": st.Page(seite_treffen, title="Treffen erfassen", icon="📝", url_path="treffen"),
    "ergebnis": st.Page(seite_ergebnis, title="Ergebnis prüfen", icon="✅", url_path="ergebnis"),
    "planung": st.Page(seite_planung, title="Projektplanung", icon="📊", url_path="planung"),
}
st.sidebar.markdown("### 🔎 Glasbox\n**ZIM-Co-Pilot** · Berater")
nav = st.navigation(list(SEITEN.values()))
nav.run()
