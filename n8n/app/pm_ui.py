"""Oberfläche fürs Projektmanagement: Übersicht aller offenen Anträge, Details je Antrag, Statistik der eingereichten Anträge, Lernen aus Erfahrung.
`h` = Helfer aus berater_app (kopf, kopier_knopf, stand_kennzahlen, SEITEN)."""
import datetime as dt
import html

import streamlit as st

import pm
import projekte as pj

BALL = {"Kunde": ("🧑‍💼 Kunde", "#a16207", "#fefce8"), "Berater": ("🧭 Berater", "#0f766e", "#ecfdf5"), "App": ("🤖 App", "#1d4ed8", "#eff6ff")}
KANAL = {"Treffen": "🤝", "Telefonat": "📞", "E-Mail": "✉️"}
esc = html.escape


def _datum(s):
    try:
        return dt.date.fromisoformat(str(s)[:10]).strftime("%d.%m.%Y")
    except Exception:  # noqa: BLE001
        return "–"


def frist_text(s):
    if not s["frist"]:
        return "kein Termin" + (" · ZIM hat keine Einreichfrist" if "ZIM" in s["programm"] else "")
    t = s["tage_bis_frist"]
    return f"{_datum(s['frist'])} · " + (f"in {t} Tagen" if t >= 0 else f"{-t} Tage überfällig")


def chip(text, farbe, grund):
    return f"<span style='display:inline-block;background:{grund};color:{farbe};font-weight:700;font-size:.82rem;padding:2px 10px;border-radius:99px;border:1px solid {farbe}33'>{esc(text)}</span>"


NOTE_FARBE = {"stark": "#0f766e", "ausreichend": "#eab308", "schwach": "#f97316", "fehlt": "#dc2626"}
def reise_html(s, kz):
    """Der Weg eines Antrags als Spielstand: Antrag → Gutachter-Sicht → Offene Fragen → Einreichen."""
    noten = kz["noten"]
    alle_ok = bool(noten) and all(n in ("stark", "ausreichend") for n in noten.values())
    alle_stark = bool(noten) and kz["n_stark"] == kz["n_krit"]
    fragen = s["fragen_offen"]
    gesamt_fragen = fragen + kz["fragen_beantwortet"]
    bereit = alle_ok and fragen == 0 and kz["offene_stellen"] == 0
    anteil_punkte = kz["punkte"] / kz["maximal"] if kz["maximal"] else 0
    anteil_fragen = kz["fragen_beantwortet"] / gesamt_fragen if gesamt_fragen else 1
    reife = round(100 * (0.2 + 0.5 * anteil_punkte + 0.3 * anteil_fragen))
    punkte_kreise = "".join(f"<span title='{esc(str(kr))}: {esc(str(n))}' style='display:inline-block;width:13px;height:13px;border-radius:50%;margin:0 2px;background:{NOTE_FARBE.get(n, '#cbd5e1')}'></span>"
                            for kr, n in noten.items())
    fehlt = [t for t, ok in ((f"{kz['n_krit'] - kz['n_stark']} Kriterien noch nicht „stark“", alle_stark), (f"{fragen} Fragen offen", fragen == 0),
                            (f"{kz['offene_stellen']} offene Stellen im Text", kz["offene_stellen"] == 0)) if not ok]

    def station(sym, titel, wert, detail, zustand):  # zustand: fertig | laeuft | gesperrt
        farbe = {"fertig": "#0f766e", "laeuft": "#ca8a04", "gesperrt": "#94a3b8"}[zustand]
        grund = {"fertig": "#ecfdf5", "laeuft": "#fefce8", "gesperrt": "#f1f5f9"}[zustand]
        marke = {"fertig": "✓", "laeuft": "●", "gesperrt": "🔒"}[zustand]
        return (f"<div style='flex:1;min-width:150px;background:{grund};border:1px solid {farbe}55;border-radius:12px;padding:10px 12px'>"
                f"<div style='display:flex;justify-content:space-between;font-size:.82rem;color:{farbe};font-weight:700'><span>{sym} {esc(titel)}</span><span>{marke}</span></div>"
                f"<div style='font-size:1.35rem;font-weight:800;line-height:1.3'>{wert}</div><div style='font-size:.82rem;color:#475569'>{detail}</div></div>")

    pfeil = "<div style='align-self:center;color:#94a3b8;font-weight:700'>→</div>"
    stationen = pfeil.join([
        station("✍️", "Antrag", f"Stand {s['stand']}", f"≈ {kz['seiten']} Seiten", "fertig"),
        station("⚖️", "Gutachter-Sicht", f"{kz['punkte']} <span style='font-size:.9rem;color:#64748b'>/ {kz['maximal']} Punkte</span>",
                f"{punkte_kreise}<br>{kz['n_stark']} von {kz['n_krit']} Kriterien „stark“", "fertig" if alle_stark else "laeuft"),
        station("❓", "Offene Fragen", str(fragen), f"{kz['fragen_beantwortet']} schon beantwortet" if fragen else "alles geklärt", "fertig" if fragen == 0 else "laeuft"),
        station("📨", "Einreichen", "bereit 🚀" if bereit else "noch nicht", "alle Kriterien erfüllt, keine Fragen offen" if bereit else esc(" · ".join(fehlt[:2])), "fertig" if bereit else "gesperrt"),
    ])
    return (f"<div style='margin:10px 0 6px 0'><div style='display:flex;justify-content:space-between;font-size:.85rem;color:#475569'><span>Weg zur Einreichung</span><span style='font-weight:700;color:#0f766e'>{reife} %</span></div>"
            f"<div style='background:#e2e8f0;border-radius:99px;height:9px;margin:4px 0 10px 0'><div style='width:{reife}%;background:linear-gradient(90deg,#14b8a6,#0f766e);height:9px;border-radius:99px'></div></div>"
            f"<div style='display:flex;gap:8px;flex-wrap:wrap'>{stationen}</div></div>")


def kennzahlen_kompakt(k, h, mit_link=True, reise=None):
    """Die wichtigsten Werte aus Gutachter-Sicht in einer Zeile; Details in der Gutachter-Sicht."""
    e, p = pj.ergebnis(k), pj.projekt(k)
    if not e:
        st.caption("Noch kein Antragsentwurf.")
        if mit_link and st.button("→ Ersten Input vom Kunden erfassen", key=f"pm_neu_{k}"):
            st.session_state["projekt"] = k
            st.switch_page(h["SEITEN"]["treffen"])
        return
    kz = h["stand_kennzahlen"](k, p, e)
    if reise is not None:  # offene Anträge: der Weg zur Einreichung als Spielstand
        st.markdown(reise_html(reise, kz), unsafe_allow_html=True)
    else:
        c = st.columns(4)
        c[0].metric("Gutachter-Punkte", f"{kz['punkte']} / {kz['maximal']}")
        c[1].metric("Kriterien „stark“", f"{kz['n_stark']} / {kz['n_krit']}")
        c[2].metric("Umfang", f"≈ {kz['seiten']} Seiten", help=f"{kz['woerter']:,} Wörter".replace(",", "."))
        c[3].metric("Offene Stellen im Text", kz["offene_stellen"])
    if mit_link and st.button("→ Antrag und Gutachter-Sicht öffnen", key=f"pm_auf_{k}"):
        st.session_state["projekt"] = k
        st.switch_page(h["SEITEN"]["ergebnis"])


def projekt_ansicht(k, h, ort="pm"):
    """Details zu einem Antrag: offene Punkte nach Klärungsweg, Nachfassen, Termine, bisherige Kontakte, Einreichen."""
    p, s = pj.projekt(k), pm.status(k)
    firma = s["firma"]
    gespraech, mail = pm.offene_punkte_nach_weg(k)
    key = lambda x: f"{ort}_{k}_{x}"

    # ---- Offene Punkte ----
    def liste(titel, fragen, leer):
        st.markdown(f"**{titel} ({len(fragen)})**")
        if not fragen:
            st.caption(leer)
        zeilen = ""
        for q in fragen:
            warte = (f"beim Kunden seit {q['wartet_tage']} Tagen" if q["beim_kunden"] and q["wartet_tage"] is not None else ("noch nicht gestellt" if not q["beim_kunden"] else "beim Kunden"))
            farbe = "#b91c1c" if q["beim_kunden"] and (q["wartet_tage"] or 0) >= pm.NACHFASSEN_TAGE else "#64748b"
            zeilen += (f"<div style='margin:0 0 8px 0'><span class='gb-chip'>{q['id']}</span> <span style='font-size:.8rem;color:{farbe}'>Prio {q.get('prioritaet', '–')} · "
                       f"{esc(str(q.get('adressat', '')).replace('Kunde: ', ''))} · {warte}{' · nachgefasst am ' + _datum(q['nachgefasst_am']) if q.get('nachgefasst_am') else ''}</span>"
                       f"<div>{esc(q['frage'])}</div></div>")
        if zeilen:
            st.markdown(zeilen, unsafe_allow_html=True)
    c1, c2 = st.columns(2, gap="large")
    with c1:
        liste("🗓 Tagesordnung für das nächste Treffen oder Telefonat", gespraech, "Nichts für ein Gespräch offen.")
    with c2:
        liste("✉️ Per E-Mail klären", mail, "Nichts per E-Mail offen.")
    st.caption("Aufteilung nach dem Abstimmungsweg des Kunden (Reiter „Fragen an den Kunden“): dringende Fragen und Abbildungs-Anfragen per E-Mail, der Rest im Gespräch.")

    # ---- Nachfassen ----
    if s["nachfassen"]:
        with st.container(border=True):
            st.markdown(f"**🔔 Nachfassen – {len(s['nachfassen'])} Fragen warten seit mindestens {pm.NACHFASSEN_TAGE} Tagen auf Antwort**")
            text = st.text_area("Erinnerung (Entwurf – bitte prüfen)", pm.erinnerungsmail(firma, "", s["nachfassen"]), height=230, key=key("nf_text"))
            b1, b2 = st.columns([1, 2])
            with b1:
                h["kopier_knopf"]("Erinnerung kopieren", text, key("nf_kopie"))
            if b2.button("✓ Als nachgefasst vermerken", key=key("nf_ok"), help="Die Erinnerung wird erst in 7 Tagen wieder vorgeschlagen."):
                pm.nachgefasst(k, [q["id"] for q in s["nachfassen"]])
                st.rerun()

    # ---- Termine ----
    st.markdown("**📅 Geplante Termine**")
    termine = sorted(p.get("termine") or [], key=lambda t: t.get("datum") or "")
    if not [t for t in termine if not t.get("erledigt")]:
        st.caption("Kein Termin geplant.")
    for t in [t for t in termine if not t.get("erledigt")]:
        a, b, c = st.columns([8, 2, 1])
        a.markdown(f"{KANAL.get(t['art'], '•')} **{_datum(t['datum'])}** · {esc(t['art'])}" + (f" mit {esc(t['mit'])}" if t.get("mit") else "") + (f" – {esc(t['thema'])}" if t.get("thema") else ""))
        if b.button("✓ erledigt", key=key(f"t_ok_{t['id']}")):
            pm.termin_setzen(k, t["id"], erledigt=True); st.rerun()
        if c.button("", icon=":material/delete:", key=key(f"t_del_{t['id']}")):
            pm.termin_setzen(k, t["id"], loeschen=True); st.rerun()
    with st.expander("➕ Termin eintragen"):
        a, b, c = st.columns([2, 2, 3])
        art = a.selectbox("Art", ["Treffen", "Telefonat"], key=key("t_art"))
        datum = b.date_input("Datum", format="DD.MM.YYYY", key=key("t_datum"))
        mit = c.text_input("Mit wem", key=key("t_mit"))
        thema = st.text_input("Thema (optional – die Tagesordnung kommt aus den offenen Fragen)", key=key("t_thema"))
        if st.button("Termin speichern", key=key("t_neu")):
            pm.termin_hinzufuegen(k, art, datum.isoformat(), mit, thema); st.rerun()

    # ---- Bisherige Kontakte ----
    kon = pm.kontakte(k)
    with st.expander(f"🕓 Bisherige Kontakte ({len(kon)})"):
        if not kon:
            st.caption("Noch kein Kontakt erfasst.")
        for x in kon:
            st.markdown(f"{KANAL.get(x.get('art'), '•')} **{_datum(x.get('datum'))}** · {esc(x.get('art', ''))}" + (f" · {esc(x['von'])}" if x.get("von") else "")
                        + (f" → eingearbeitet in Stand {x['eingearbeitet_in']}" if x.get("eingearbeitet_in") else " → **noch nicht eingearbeitet**")
                        + f"<br><span class='gb-klein'>{esc((x.get('text') or '')[:180])}{'…' if len(x.get('text') or '') > 180 else ''}</span>", unsafe_allow_html=True)

    # ---- Einreichen ----
    with st.expander("📨 Antrag eingereicht?"):
        st.caption("Mit dem Einreichen wandert der Antrag in die Statistik. Dort trägst du später das Ergebnis und die Rückmeldung der Prüfer ein – daraus lernt die App.")
        a, b = st.columns([2, 3])
        d = a.date_input("Eingereicht am", format="DD.MM.YYYY", key=key("ein_datum"))
        if b.button("Als eingereicht vermerken", key=key("ein_ok")):
            pm.einreichen(k, d.isoformat()); st.rerun()


def uebersicht(h):
    """Alle offenen Anträge (Teil der Seite „Projekte“): wer ist am Zug, worauf warten wir, was steht als Nächstes an."""
    stats = [pm.status(k) for k in pm.offene_projekte()]
    if not stats:
        st.info("Keine offenen Anträge.")
        return
    rang = {"Berater": 0, "Kunde": 1, "App": 2}
    for s in sorted(stats, key=lambda s: (rang[s["ball"]], s["tage_bis_frist"] if s["tage_bis_frist"] is not None else 9999)):
        k = s["k"]
        with st.container(border=True):
            name, farbe, grund = BALL[s["ball"]]
            a, b = st.columns([5, 3])
            a.markdown(f"<div style='font-size:1.1rem;font-weight:700'>{esc(s['firma'])} <span class='gb-klein' style='font-weight:400'>· {esc(s['programm'])} · Stand {s['stand']}</span></div>"
                       f"<div style='margin:5px 0'>{chip('am Zug: ' + name, farbe, grund)} "
                       + (chip("🔔 nachfassen", "#b91c1c", "#fef2f2") if s["nachfassen"] else "") + f"</div><div>{esc(s['schritt'])}</div>", unsafe_allow_html=True)
            b.markdown(f"<div class='gb-klein'>Frist / Zieltermin</div><div style='font-weight:600'>{esc(frist_text(s))}</div>"
                       f"<div class='gb-klein' style='margin-top:4px'>in Arbeit seit {s['dauer_tage'] if s['dauer_tage'] is not None else '–'} Tagen · {s['fragen_offen']} Fragen offen"
                       + (f" · nächster Termin {_datum(min(t['datum'] for t in s['termine_offen']))}" if s["termine_offen"] else "") + "</div>", unsafe_allow_html=True)
            kennzahlen_kompakt(k, h, reise=s)
            with st.expander("Details: Tagesordnung, offene Punkte, Termine, Kontakte"):
                projekt_ansicht(k, h)


def _balken(anteile, gesamt):
    """Ein gestapelter Balken: wohin ist die Zeit gegangen."""
    farben = {"kunde": ("#ca8a04", "gewartet auf den Kunden"), "berater": ("#0f766e", "beim Berater"), "unklar": ("#cbd5e1", "nicht zuordenbar")}
    if not gesamt:
        return ""
    teile = "".join(f"<div title='{name}: {anteile[f]} Tage' style='width:{100 * anteile[f] / gesamt:.1f}%;background:{farbe};height:22px'></div>" for f, (farbe, name) in farben.items() if anteile[f])
    legende = " · ".join(f"<span style='color:{farbe};font-weight:700'>■</span> {name}: {anteile[f]} Tage ({100 * anteile[f] / gesamt:.0f} %)" for f, (farbe, name) in farben.items())
    return f"<div style='display:flex;border-radius:6px;overflow:hidden;gap:2px'>{teile}</div><div class='gb-klein' style='margin-top:4px'>{legende}</div>"


def kpis(h):
    """Eingereichte Anträge (Teil der Seite „Projekte“): KPIs, Engpässe, Ergebnis und Rückmeldung der Prüfer je Antrag."""
    zu = pm.abgeschlossene_projekte()
    if not zu:
        st.info("Noch kein Antrag eingereicht. Im Reiter „Offene Anträge“ beim Antrag unter „Antrag eingereicht?“ vermerken – dann erscheinen hier die KPIs.")
    else:
        st_ = pm.statistik(zu)
        m = st.columns(5)
        m[0].metric("Eingereichte Anträge", st_["anzahl"], help=f"bewilligt {st_['bewilligt']} · abgelehnt {st_['abgelehnt']} · Ergebnis offen {st_['offen']}")
        m[1].metric("Erfolgsquote", f"{st_['erfolgsquote']} %" if st_["erfolgsquote"] is not None else "–", help="Bewilligt von allen entschiedenen Anträgen")
        m[2].metric("Ø Dauer bis Einreichung", f"{st_['dauer_tage']:g} Tage".replace(".", ",") if st_["dauer_tage"] is not None else "–", help="Vom ersten Kontakt bis zur Einreichung")
        m[3].metric("Ø Antwortzeit des Kunden", f"{st_['antwortzeit_kunde']:g} Tage".replace(".", ",") if st_["antwortzeit_kunde"] is not None else "–", help="Von der Frage bis zur Antwort")
        m[4].metric("Ø Rechenzeit der App", f"{st_['app_minuten']:g}".replace(".", ",") + " Min." if st_["app_minuten"] is not None else "–", help="Summe aller Läufe je Antrag")
        st.markdown("#### Engpässe – wohin ist die Zeit gegangen?")
        st.markdown(_balken(st_["anteile"], st_["gesamt_tage"]) or "<span class='gb-klein'>Noch keine Zeitdaten.</span>", unsafe_allow_html=True)
        st.caption("Je Abschnitt zwischen zwei Kontakten: bis die Fragen als gesendet vermerkt sind, liegt die Zeit beim Berater, danach beim Kunden. "
                   "„Nicht zuordenbar“ heißt: Fragen wurden nicht als gesendet vermerkt (Reiter „Fragen an den Kunden“ → „Als gesendet markieren“).")
        st.markdown("#### Anträge")
        for k in zu:
            p = pj.projekt(k)
            ab, z = p.get("abschluss") or {}, pm.zeitanteile(k) or {}
            sym = {"bewilligt": "✅", "abgelehnt": "⛔", "zurückgezogen": "↩", "offen": "⏳"}.get(ab.get("ergebnis"), "⏳")
            with st.expander(f"{sym} {p['stammdaten'].get('firma', k)} · eingereicht {_datum(ab.get('eingereicht_am'))} · {z.get('gesamt', '–')} Tage · {z.get('staende', '–')} Stände · Ergebnis: {ab.get('ergebnis', 'offen')}"):
                st.markdown(_balken({f: z.get(f, 0) for f in ("kunde", "berater", "unklar")}, z.get("gesamt", 0)), unsafe_allow_html=True)
                kennzahlen_kompakt(k, h, mit_link=False)
                a, b = st.columns(2)
                erg = a.selectbox("Ergebnis", pm.ERGEBNISSE, index=pm.ERGEBNISSE.index(ab.get("ergebnis") or "offen"), key=f"st_erg_{k}")
                erg_am = b.date_input("Bescheid vom", value=dt.date.fromisoformat(ab["ergebnis_am"]) if ab.get("ergebnis_am") else None, format="DD.MM.YYYY", key=f"st_am_{k}")
                rueck = st.text_area("Rückmeldung der Prüfer (Begründung des Bescheids, Nachforderungen, Hinweise des Projektträgers)", ab.get("rueckmeldung", ""), height=120, key=f"st_rm_{k}")
                lehren = st.text_area("Was nimmst du daraus mit? (eine Lehre je Zeile)", "\n".join(ab.get("lehren") or []), height=90, key=f"st_le_{k}")
                c1, c2, c3 = st.columns([1, 1, 2])
                if c1.button("Speichern", key=f"st_ok_{k}", type="primary"):
                    pm.abschluss_speichern(k, erg, erg_am.isoformat() if erg_am else None, rueck, lehren); st.rerun()
                if c2.button("Antrag ansehen", key=f"st_sehen_{k}"):
                    st.session_state["projekt"] = k
                    st.switch_page(h["SEITEN"]["ergebnis"])
                if c3.button("Wieder öffnen (doch noch nicht eingereicht)", key=f"st_auf_{k}"):
                    pm.wieder_oeffnen(k); st.rerun()



def lernen():
    """Erfahrungsspeicher (Teil der Seite „Projekte“): aus Bescheiden und Berater-Feedback werden freigegebene Regeln für alle Agenten."""
    st.caption("Gesammelt werden: Ergebnisse und Rückmeldungen der Prüfer, deine Lehren, deine Urteile zu Fassungen und deine Korrekturen an KI-Vorschlägen. "
               "Daraus leitet die App auf Knopfdruck Regel-Vorschläge ab. Eine Regel gilt erst, wenn du sie freigibst – dann beachten sie alle Agenten in allen künftigen Läufen.")
    d = pm.erfahrung()
    vorschlaege = [r for r in d["regeln"] if r["status"] == "vorgeschlagen"]
    aktiv = [r for r in d["regeln"] if r["status"] == "aktiv"]
    material = pm.rohmaterial()
    a, b = st.columns([2, 3])
    a.metric("Aktive Regeln", len(aktiv))
    b.metric("Gesammeltes Material", f"{material.count(chr(10) + '- ') + (1 if material.startswith('###') else 0)} Einträge aus {material.count('### ')} Anträgen")
    if st.button("🔍 Erfahrungen auswerten – Regeln vorschlagen", disabled=not material.strip(),
                 help="Eine KI-Anfrage über das gesammelte Material. Sinnvoll alle paar Wochen oder nach einem neuen Bescheid."):
        with st.spinner("Das Material wird ausgewertet …"):
            try:
                n, hinweis = pm.regeln_ableiten()
                st.session_state["_lern_meldung"] = hinweis or f"{n} neue Vorschläge."
            except Exception as ex:  # noqa: BLE001
                st.session_state["_lern_meldung"] = f"Auswertung nicht möglich: {ex}"
        st.rerun()
    if st.session_state.get("_lern_meldung"):
        st.info(st.session_state.pop("_lern_meldung"))
    if vorschlaege:
        st.markdown(f"#### Vorschläge zur Freigabe ({len(vorschlaege)})")
    for r in vorschlaege:
        with st.container(border=True):
            c1, c2, c3 = st.columns([10, 2, 2])
            c1.markdown(f"<span class='gb-chip'>{esc(r['bereich'])}</span><div style='font-weight:600;margin:4px 0'>{esc(r['text'])}</div>"
                        f"<div class='gb-klein'>Grundlage: {esc(r.get('begruendung', ''))}</div>", unsafe_allow_html=True)
            if c2.button("✓ Freigeben", key=f"rg_ok_{r['id']}"):
                pm.regel_status(r["id"], "aktiv"); st.rerun()
            if c3.button("✕ Verwerfen", key=f"rg_no_{r['id']}"):
                pm.regel_status(r["id"], "verworfen"); st.rerun()
    st.markdown(f"#### Aktive Regeln ({len(aktiv)})")
    if not aktiv:
        st.caption("Noch keine. Regeln entstehen aus freigegebenen Vorschlägen – oder du trägst unten selbst eine ein.")
    for r in aktiv:
        c1, c2 = st.columns([12, 2])
        c1.markdown(f"<span class='gb-chip'>{esc(r['bereich'])}</span> {esc(r['text'])} <span class='gb-klein'>· {esc(r.get('quelle', ''))} · seit {_datum(r.get('am'))}</span>", unsafe_allow_html=True)
        if c2.button("Abschalten", key=f"rg_aus_{r['id']}"):
            pm.regel_status(r["id"], "verworfen"); st.rerun()
    with st.expander("➕ Eigene Regel eintragen"):
        a, b = st.columns([4, 2])
        text = a.text_input("Regel (ein Satz, allgemein formuliert – ohne Kundennamen)", key="rg_neu_text")
        bereich = b.selectbox("Bereich", pm.BEREICHE, key="rg_neu_bereich")
        if st.button("Regel speichern", key="rg_neu_ok") and text.strip():
            pm.regel_hinzufuegen(text, bereich, quelle="vom Berater eingetragen"); st.rerun()
