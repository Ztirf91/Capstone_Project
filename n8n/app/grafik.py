"""Grafiken für die Berater-App: Zeitplan der Arbeitspakete (Gantt) und Personalauslastung je Monat."""
import datetime as dt

import altair as alt
import pandas as pd

TEAL, GRAU, DUNKEL, ROT = "#0f766e", "#9aa7ad", "#12312e", "#c2410c"


def _monat(start, m):
    """Datum des Monatsbeginns von Projektmonat m (1 = Projektstart)."""
    try:
        d = dt.date.fromisoformat(str(start)[:10])
    except Exception:
        d = dt.date.today().replace(day=1)
    t = d.year * 12 + d.month - 1 + (int(m) - 1)
    return dt.date(t // 12, t % 12 + 1, 1)


def gantt(planung):
    pl = planung or {}
    start = (pl.get("projekt") or {}).get("projektstart")
    zeilen, ms = [], []
    for a in pl.get("arbeitspakete", []):
        if a.get("start_monat") is None or a.get("ende_monat") is None:
            continue
        pm = sum(float(z.get("pm") or 0) for z in a.get("personal", []))
        bestaetigt = "bestätigt" in str(a.get("freigabe", "")).lower() or "freigegeben" in str(a.get("freigabe", "")).lower()
        zeilen.append({"AP": f"{a['id']} {a.get('titel', '')}", "Beginn": _monat(start, a["start_monat"]), "Ende": _monat(start, int(a["ende_monat"]) + 1),
                       "Monate": f"M{a['start_monat']}–M{a['ende_monat']}", "PM": round(pm, 1), "Freigabe": "vom Kunden bestätigt" if bestaetigt else "noch offen",
                       "Ziel": a.get("ziel", "")})
        for m in a.get("meilensteine", []):
            ms.append({"AP": f"{a['id']} {a.get('titel', '')}", "Datum": _monat(start, int(m["monat"]) + 1) - dt.timedelta(days=4), "Meilenstein": f"M{m['monat']}: {m['text']}"})
    if not zeilen:
        return None
    df = pd.DataFrame(zeilen)
    reihen = list(df["AP"])
    basis = alt.Chart(df).encode(y=alt.Y("AP:N", sort=reihen, title=None, axis=alt.Axis(labelLimit=260, labelFontSize=12)))
    balken = basis.mark_bar(cornerRadius=4, height=18).encode(
        x=alt.X("Beginn:T", title=None, axis=alt.Axis(format="%-m/%y", grid=True, gridColor="#eef2f4", labelAngle=0)), x2="Ende:T",
        color=alt.Color("Freigabe:N", scale=alt.Scale(domain=["vom Kunden bestätigt", "noch offen"], range=[TEAL, GRAU]), legend=alt.Legend(orient="top", title=None)),
        tooltip=["AP", "Monate", alt.Tooltip("PM:Q", title="Personenmonate"), "Ziel", "Freigabe"])
    text = basis.mark_text(align="left", dx=6, color="#fff", fontSize=11, fontWeight="bold").encode(x="Beginn:T", text=alt.Text("PM:Q", format=".0f"))
    chart = balken + text.transform_calculate(PMt="datum.PM + ' PM'").encode(text="PMt:N")
    if ms:
        rauten = alt.Chart(pd.DataFrame(ms)).mark_point(shape="diamond", size=170, filled=True, color=DUNKEL, stroke="#fff", strokeWidth=2).encode(
            x="Datum:T", y=alt.Y("AP:N", sort=reihen), tooltip=["Meilenstein"])
        chart = chart + rauten
    return chart.properties(height=48 * len(zeilen) + 30).configure_view(stroke=None)


def auslastung(planung):
    """Personenmonate je Person und Projektmonat (gleichmäßig über die AP-Monate verteilt) – Überbuchung > Verfügbarkeit rot."""
    pl = planung or {}
    start = (pl.get("projekt") or {}).get("projektstart")
    pers = {p["id"]: p for p in pl.get("personal", []) if p.get("id")}
    last = {}
    for a in pl.get("arbeitspakete", []):
        s, e = a.get("start_monat"), a.get("ende_monat")
        if s is None or e is None or int(e) < int(s):
            continue
        n = int(e) - int(s) + 1
        for z in a.get("personal", []):
            for m in range(int(s), int(e) + 1):
                last[(z["person"], m)] = last.get((z["person"], m), 0) + float(z.get("pm") or 0) / n
    if not last:
        return None
    zeilen = []
    for (pid, m), v in last.items():
        p = pers.get(pid, {})
        verf = float(p.get("verfuegbarkeit_pm_pro_monat") or 1)
        zeilen.append({"Person": p.get("rolle", pid), "Monat": f"{_monat(start, m).month}/{_monat(start, m):%y}", "Nr": m, "PM": round(v, 2), "Verfügbar": verf,
                       "Zustand": "überbucht" if v > verf + 1e-9 else ("hoch" if v > 0.9 * verf else "im Rahmen")})
    df = pd.DataFrame(zeilen)
    monate = [x for _, x in sorted({(r["Nr"], r["Monat"]) for r in zeilen})]
    return alt.Chart(df).mark_rect(cornerRadius=3, stroke="#fff", strokeWidth=2).encode(
        x=alt.X("Monat:O", sort=monate, title=None, axis=alt.Axis(labelAngle=-45, labelFontSize=10)), y=alt.Y("Person:N", title=None, axis=alt.Axis(labelLimit=220, labelFontSize=12)),
        color=alt.Color("Zustand:N", scale=alt.Scale(domain=["im Rahmen", "hoch", "überbucht"], range=["#b9e3dc", TEAL, ROT]), legend=alt.Legend(orient="top", title=None)),
        tooltip=["Person", "Monat", alt.Tooltip("PM:Q", title="PM in diesem Monat"), alt.Tooltip("Verfügbar:Q", title="verfügbar PM/Monat")]
    ).properties(height=alt.Step(34)).configure_view(stroke=None)
