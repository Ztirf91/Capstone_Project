"""
Glasbox - Thuringia dashboard for Chleo: small, Tableau-ready tables + a target picture (mock-up).

Output: dashboard/tableau_thueringen/
  th_1_kennzahlen.csv        KPI tiles
  th_3_anteil_programme.csv  Thuringia's share per programme vs. population share
  th_4_kreise.geojson        district map (geometry + values) - open directly in Tableau
  th_5_fue_sektoren.csv      R&D spending by sector, Thuringia vs Germany
  zielbild_dashboard.png     how the finished dashboard should look
Run from the repo root after 01-03:  python analysis/04_thueringen_dashboard.py
"""
import json
import sys
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Polygon

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "processed"   # final outputs
I = ROOT / "data" / "interim"     # intermediate tables from 01_prepare_data.py
RAW = ROOT / "data" / "raw"
OUT = ROOT / "dashboard" / "tableau_thueringen"
OUT.mkdir(parents=True, exist_ok=True)
TODAY = pd.Timestamp("2026-11-27")
W = (2023, 2025)                                   # common window: project start 2023-2025

C_LAND, C_BUND, C_EU = "#00b894", "#257de0", "#f47230"
GREY, TXT, TXT2, GRID = "#c9c9c9", "#191919", "#666666", "#e6e6e6"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
de = lambda x, d=0: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")

KREISE = {  # AGS -> name (Thuringia, status 2024; Eisenach belongs to Wartburgkreis since 2021)
    "16051": "Erfurt", "16052": "Gera", "16053": "Jena", "16054": "Suhl", "16055": "Weimar",
    "16056": "Wartburgkreis", "16061": "Eichsfeld", "16062": "Nordhausen", "16063": "Wartburgkreis",
    "16064": "Unstrut-Hainich-Kreis", "16065": "Kyffhäuserkreis", "16066": "Schmalkalden-Meiningen",
    "16067": "Gotha", "16068": "Sömmerda", "16069": "Hildburghausen", "16070": "Ilm-Kreis",
    "16071": "Weimarer Land", "16072": "Sonneberg", "16073": "Saalfeld-Rudolstadt",
    "16074": "Saale-Holzland-Kreis", "16075": "Saale-Orla-Kreis", "16076": "Greiz", "16077": "Altenburger Land",
}
GADM_TO_NAME = {"Erfurt Städte": "Erfurt", "Gera Städte": "Gera", "Jena Städte": "Jena", "Suhl Städte": "Suhl",
                "Weimar Städte": "Weimar", "Saale-Holzland": "Saale-Holzland-Kreis", "Saale-Orla": "Saale-Orla-Kreis",
                "Unstrut-Hainich": "Unstrut-Hainich-Kreis"}

# ------------------------------------------------------------------ sources & data caveats (shown on every chart)
NOTE = {
    "kpi1": ("BuFI Tab. 1.1.3 (Destatis/Stifterverband); Eurostat",
             "Nominale Ausgaben; je Einwohner mit Bevölkerung 1.1.2024"),
    "kpi2": ("BT-Drs. 20/13977 (Bundesregierung, 26.11.2024)",
             "Nur Ländersumme der bewilligten ZIM-Mittel; Wegfall = Ø 2023–24, grobe Schätzung"),
    "kpi3": ("RIS-Monitoring TH (TAB 04/2026); Förderkatalog; CORDIS",
             "Bewilligte Zuschüsse, Projektstart 2023–25; ohne ZIM/Forschungszulage; Firmen per Rechtsform-Regel"),
    "kpi4": ("Förderkatalog des Bundes; CORDIS",
             "Namensabgleich der Firmen – Schreibvarianten können die Zahl leicht verschieben"),
    "B": ("Förderkatalog; BT-Drs. 20/13977 (ZIM) & 21/7999 (Forschungszulage); CORDIS; EU-FTS; Kohesio; Eurostat",
          "Zeiträume je Programm verschieden; Forschungszulage nur festgesetzte Beträge bis 10/2025 (jüngere Jahre fehlen); "
          "EFRE = EU-Mittel über das Land: F&E- und Transferprojekte (ohne Infrastruktur, Digitalisierung, KMU-Investitionen, Gründungsfonds); Osten erhält höhere EU-Quoten"),
    "C": ("Förderkatalog des Bundes (Export 27.11.2026); Kreisgrenzen: GADM/deutschlandGeoJSON",
          "Nur Bundes-Projektförderung an Unternehmen (Rechtsform-Regel); Ort der ausführenden Stelle; 2025/26 unvollständig"),
    "D": ("Eurostat rd_e_gerdreg (NUTS DEG, 2023); Eurostat demo_r_d2jan",
          "Regionale Sektordaten nur bis 2023; „Staat & Sonstige“ inkl. privater Org. ohne Erwerbszweck"),
}

# ------------------------------------------------------------------ load
fk = pd.read_csv(I / "foerderkatalog_projects.csv", low_memory=False, parse_dates=["start", "ende"])
fk = fk[fk.fue_projekt]
firms = fk[fk.recipient_type == "Unternehmen"]
th_f = firms[firms.land == "Thüringen"]
co = pd.read_csv(I / "cordis_he_de_participants.csv", low_memory=False)
co_th_f = co[(co.land == "Thüringen") & (co.org_type == "Unternehmen")]
ff = pd.read_csv(D / "funding_flows.csv")
share = pd.read_csv(D / "agg_flows_th_share.csv")
fti_org = pd.read_csv(I / "th_fti_by_org_type.csv")
rd = pd.read_csv(I / "rd_by_land.csv")
pop = pd.read_csv(I / "population_land.csv").set_index("land")["population"]

# ------------------------------------------------------------------ 2 sources for Thuringian companies
w_fk = th_f[th_f.start_year.between(*W)]
w_he = co_th_f[co_th_f.start_year.between(*W)]
fti_u = fti_org[fti_org.organisationstyp == "Unternehmen"].iloc[0]
zim = ff[(ff.programm == "ZIM") & (ff.land == "Thüringen") & ff.jahr.isin([2023, 2024])]
fz = ff[(ff.programm == "Forschungszulage") & (ff.land == "Thüringen")]
src = pd.DataFrame([
    dict(ebene="Land", quelle="FTI-Thüringen (Landesprogramm)", zeitraum="Start 2023–25", vergleichbar=True,
         mio_eur=fti_u.zuschuesse_eur / 1e6, projekte=fti_u.projekte, unternehmen=fti_u.akteure),
    dict(ebene="Bund", quelle="Bundes-Projektförderung (Förderkatalog)", zeitraum="Start 2023–25", vergleichbar=True,
         mio_eur=w_fk.foerdersumme_eur.sum() / 1e6, projekte=len(w_fk), unternehmen=w_fk.recipient_id.nunique()),
    dict(ebene="EU", quelle="Horizon Europe inkl. EIC", zeitraum="Start 2023–25", vergleichbar=True,
         mio_eur=w_he.ec_contribution_eur.sum() / 1e6, projekte=w_he.projectID.nunique(),
         unternehmen=w_he.recipient_id.nunique()),
    dict(ebene="Bund", quelle="ZIM (nur Ländersumme)", zeitraum="Bewilligt 2023–24", vergleichbar=False,
         mio_eur=zim.betrag_eur.sum() / 1e6, projekte=None, unternehmen=None),
    dict(ebene="Bund", quelle="Forschungszulage (nur Ländersumme)", zeitraum="Festgesetzt 2020–24", vergleichbar=False,
         mio_eur=fz.betrag_eur.sum() / 1e6, projekte=None, unternehmen=int(fz.anzahl.sum())),
])
src["label"] = ["Land: FTI-Thüringen", "Bund: Projektförderung", "EU: Horizon Europe / EIC",
                "Bund: ZIM *", "Bund: Forschungszulage *"]
src["mio_eur"] = src.mio_eur.round(1)
firm_total = src[src.vergleichbar].mio_eur.sum()

# ------------------------------------------------------------------ 3 share per programme
keep = {"ZIM": "ZIM", "KMU-innovativ": "KMU-innovativ", "EIC Accelerator": "EIC Accelerator",
        "Energieforschung (BMWE)": "Energieforschung (BMWE)", "Forschungszulage": "Forschungszulage",
        "Horizon Europe (ohne EIC)": "Horizon Europe", "Innovation Fund": "Innovation Fund",
        "EFRE F&E- & Transferprojekte 2021–2027": "EFRE F&E & Transfer"}
sh = share[share.programm.isin(keep)].copy()
sh["programm"] = sh.programm.map(keep)
sh = sh[["ebene", "programm", "periode", "thueringen_eur", "th_anteil_pct"]]
sh["thueringen_mio_eur"] = (sh.pop("thueringen_eur") / 1e6).round(1)
sh["th_anteil_pct"] = sh.th_anteil_pct.round(2)
sh["bevoelkerungsanteil_pct"] = round(pop["Thüringen"] / pop["Deutschland"] * 100, 2)
sh["ueber_unter"] = (sh.th_anteil_pct >= sh.bevoelkerungsanteil_pct).map({True: "über Bevölkerungsanteil",
                                                                          False: "unter Bevölkerungsanteil"})
sh = sh.sort_values("th_anteil_pct", ascending=False)
sh["quelle"], sh["hinweis"] = NOTE["B"]
sh.to_csv(OUT / "th_3_anteil_programme.csv", index=False, encoding="utf-8-sig")

# ------------------------------------------------------------------ 4 districts (company projects, start 2019-2026)
th_f = th_f.assign(ags=th_f.kreis_code.astype("Int64").astype(str))
kr = th_f.groupby("ags").agg(mio_eur=("foerdersumme_eur", lambda x: x.sum() / 1e6), projekte=("fkz", "size"),
                              unternehmen=("recipient_id", "nunique")).reset_index()
kr["kreis"] = kr.ags.map(KREISE)
kr = kr.groupby("kreis", as_index=False)[["mio_eur", "projekte", "unternehmen"]].sum()
end = th_f[(th_f.ende >= TODAY) & (th_f.ende < TODAY + pd.DateOffset(months=24))]
leads = end.assign(kreis=end.kreis_code.astype("Int64").astype(str).map(KREISE)).groupby("kreis").recipient_id.nunique()
kr["leads_24m_unternehmen"] = kr.kreis.map(leads).fillna(0).astype(int)
gj = json.load(open(RAW / "geo" / "kreise.geojson", encoding="utf-8"))
feats = []
vals = kr.set_index("kreis")
for f in gj["features"]:
    if f["properties"]["NAME_1"] != "Thüringen":
        continue
    name = GADM_TO_NAME.get(f["properties"]["NAME_3"], f["properties"]["NAME_3"])
    v = vals.loc[name] if name in vals.index else None
    feats.append({"type": "Feature", "geometry": f["geometry"], "properties": {
        "kreis": name,
        "foerderung_firmen_mio_eur": round(float(v.mio_eur), 1) if v is not None else 0.0,
        "projekte_firmen": int(v.projekte) if v is not None else 0,
        "gefoerderte_unternehmen": int(v.unternehmen) if v is not None else 0,
        "leads_24m_unternehmen": int(v.leads_24m_unternehmen) if v is not None else 0,
        "quelle": NOTE["C"][0], "hinweis": NOTE["C"][1]}})
assert len(feats) == 22 and all(ft["properties"]["kreis"] in set(KREISE.values()) for ft in feats)
json.dump({"type": "FeatureCollection", "features": feats}, open(OUT / "th_4_kreise.geojson", "w", encoding="utf-8"),
          ensure_ascii=False)

# ------------------------------------------------------------------ 5 R&D spending by sector, Thuringia vs Germany
sec_raw = pd.read_csv(I / "rd_by_sector_de_th.csv")
sy = int(sec_raw[(sec_raw.region == "Thüringen") & (sec_raw.sector == "Wirtschaft")].year.max())
sr = sec_raw[(sec_raw.year == sy) & (sec_raw.sector != "Gesamt")].copy()
sr["sektor"] = sr.sector.replace({"Staat (außeruniv. Forschung)": "Staat & Sonstige",
                                  "Private Org. ohne Erwerbszweck": "Staat & Sonstige"})
sr = sr.groupby(["region", "sektor"], as_index=False).rd_mio_eur.sum()
sr["anteil_pct"] = (sr.rd_mio_eur / sr.groupby("region").rd_mio_eur.transform("sum") * 100).round(1)
sr["eur_je_einwohner"] = (sr.rd_mio_eur * 1e6 / sr.region.map(pop)).round(0)
sr["gesamt_mio_eur"] = sr.groupby("region").rd_mio_eur.transform("sum").round(0)
sr["jahr"] = sy
sr["sektor_nr"] = sr.sektor.map({"Wirtschaft": 1, "Hochschulen": 2, "Staat & Sonstige": 3})
sr = sr.sort_values(["region", "sektor_nr"])
sr["rd_mio_eur"] = sr.rd_mio_eur.round(1)
sr["quelle"], sr["hinweis"] = NOTE["D"]
sr.to_csv(OUT / "th_5_fue_sektoren.csv", index=False, encoding="utf-8-sig")
bus = sr[sr.sektor == "Wirtschaft"].set_index("region")

# ------------------------------------------------------------------ potential figures
all_s = th_f.groupby("recipient_id").foerdersumme_eur.sum().sort_values(ascending=False)
top10 = all_s.head(int(len(all_s) * 0.1)).sum() / all_s.sum() * 100
raw = pd.read_csv(RAW / "foekat" / "foekat_ab2019.csv", sep=";", encoding="cp1252", dtype=str,
                  keep_default_na=False, usecols=[0, 5])
raw.columns = ["fkz", "name"]
raw = raw.apply(lambda s: s.astype(str).str.replace(r'^="|"$', "", regex=True))
norm = lambda x: re.sub(r"[^a-z0-9]", "", re.sub(r"gmbh|co\.?|kg|ag|mbh|&", "", str(x).lower()))
fk_names = set(raw[raw.fkz.isin(th_f.fkz)].name.map(norm))
o = pd.read_csv(RAW / "cordis" / "he" / "organization.csv", sep=";", dtype=str,
                usecols=["name", "country", "nutsCode", "activityType"])
he_names = set(o[(o.country == "DE") & o.nutsCode.str.startswith("DEG", na=False) & (o.activityType == "PRC")].name.map(norm))
no_eu = len(fk_names - he_names)

rd_th = rd[(rd.land == "Thüringen") & (rd.year == rd.year.max())].rd_mio_eur.iloc[0]
kpi = pd.DataFrame([
    dict(nr=1, kennzahl=f"F&E-Ausgaben Thüringen {int(rd.year.max())}", wert=f"{de(rd_th/1000,1)} Mrd. €",
         zusatz=f"{de(rd_th/pop['Thüringen']*1e6)} € je Einwohner (Bund: {de(137060/pop['Deutschland']*1e6)} €)"),
    dict(nr=2, kennzahl="Wegfall durch ZIM-Stopp", wert=f"≈ {de(zim.betrag_eur.sum() / 2 / 1e6)} Mio. € / Jahr",
         zusatz="Ø ZIM an Thüringen 2023–24; Antragsstopp seit 07.07.2026"),
    dict(nr=3, kennzahl="Fördergeld an Thüringer Unternehmen", wert=f"{de(firm_total)} Mio. €",
         zusatz="Land + Bund + EU, Projektstart 2023–25"),
    dict(nr=4, kennzahl="Geförderte Firmen ohne EU-Projekt", wert=f"{de(no_eu)} von {de(len(fk_names))}",
         zusatz="Firmen mit Bundesförderung seit 2019 ohne Horizon-Teilnahme"),
    dict(nr=5, kennzahl="Firmen mit auslaufendem Bundesprojekt", wert=de(end.recipient_id.nunique()),
         zusatz="Projektende in den nächsten 24 Monaten – Anschluss-Leads"),
    dict(nr=6, kennzahl="Konzentration", wert=f"{de(top10)} %",
         zusatz="des Bundesgelds an Thüringer Firmen geht an die oberen 10 % der Firmen"),
])
kpi["quelle"] = [NOTE[f"kpi{i}"][0] for i in (1, 2, 3, 4)] + [NOTE["C"][0], NOTE["kpi4"][0]]
kpi["hinweis"] = [NOTE[f"kpi{i}"][1] for i in (1, 2, 3, 4)] + [NOTE["C"][1], "Firmen per Rechtsform-Regel, gehashte Namen"]
kpi.to_csv(OUT / "th_1_kennzahlen.csv", index=False, encoding="utf-8-sig")
print(kpi.to_string(index=False)); print(src.to_string(index=False)); print(sh.to_string(index=False))
print(sr.to_string(index=False)); print(kr.sort_values("mio_eur", ascending=False).to_string(index=False))

# ------------------------------------------------------------------ target picture (mock-up of the dashboard)
COL = {"Land": C_LAND, "Bund": C_BUND, "EU": C_EU}
SC = {"Wirtschaft": "#6a4ce2", "Hochschulen": "#9c9c9c", "Staat & Sonstige": GREY}  # blue/orange/green = Bund/EU/Land
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": GRID, "xtick.color": TXT2, "ytick.color": TXT2})
fig = plt.figure(figsize=(16, 10.5), dpi=130)
fig.text(0.02, 0.975, "Thüringen: Woher das Fördergeld für Unternehmen kommt – und wo es fehlt",
         fontsize=17, fontweight="bold", color=TXT, va="top")
fig.text(0.02, 0.945, "F&E- und Innovationsförderung an Thüringer Unternehmen · EU, Bund, Land · Stand 27.11.2026",
         fontsize=10.5, color=TXT2, va="top")


def note(x, y, key, width=0.45):
    import textwrap
    q, h = NOTE[key]
    txt = textwrap.fill("Quelle: " + q, int(width * 230)) + chr(10) + textwrap.fill("Hinweis: " + h, int(width * 230))
    fig.text(x, y, txt, fontsize=6.8, color="#7a7a7a", va="top", linespacing=1.25)


def head(ax, t, sub, y=1.0):
    ax.text(0, y + 0.13, t, transform=ax.transAxes, fontsize=11.5, fontweight="bold", color=TXT)
    ax.text(0, y + 0.05, sub, transform=ax.transAxes, fontsize=8.5, color=TXT2)


for i, r in enumerate(kpi.iloc[[0, 1, 2, 3]].itertuples()):
    ax = fig.add_axes([0.02 + i * 0.245, 0.785, 0.225, 0.115]); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, color="#f5f7fa", zorder=0))
    ax.text(0.05, 0.80, f"({r.nr}) " + r.kennzahl, fontsize=9.5, color=TXT2, transform=ax.transAxes)
    ax.text(0.05, 0.45, r.wert, fontsize=19, fontweight="bold", color=TXT, transform=ax.transAxes)
    ax.text(0.05, 0.24, r.zusatz, fontsize=7.8, color=TXT2, transform=ax.transAxes)
    ax.text(0.05, 0.06, "Quelle: " + r.quelle, fontsize=6.3, color="#8a8a8a", transform=ax.transAxes)

# C map (left, tall)
ax = fig.add_axes([0.02, 0.15, 0.42, 0.55])
bins = [0, 5, 10, 25, 50, 100, 10_000]
for ft in feats:
    v = ft["properties"]["foerderung_firmen_mio_eur"]
    c = SEQ[next(i for i in range(len(bins) - 1) if v < bins[i + 1])]
    g = ft["geometry"]
    for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
        ax.add_patch(Polygon(poly[0], closed=True, facecolor=c, edgecolor="white", lw=1))
kv = {ft["properties"]["kreis"]: ft["properties"]["foerderung_firmen_mio_eur"] for ft in feats}
for name, xy, txy in [("Jena", (11.59, 50.92), (12.25, 51.55)), ("Erfurt", (11.03, 50.98), (10.1, 51.68)),
                      ("Ilm-Kreis", (10.92, 50.72), (9.75, 50.25))]:
    ax.annotate(f"{name}: {de(kv[name])} Mio. €", xy=xy, xytext=txy, fontsize=9, fontweight="bold", color=TXT,
                arrowprops=dict(arrowstyle="-", color=TXT2, lw=0.8))
ax.set_xlim(9.6, 13.0); ax.set_ylim(50.1, 51.8); ax.set_aspect(1.55); ax.axis("off")
ax.legend([plt.Rectangle((0, 0), 1, 1, color=SEQ[i]) for i in range(len(bins) - 1)],
          [f"{de(bins[i])}–{de(bins[i+1])}" for i in range(len(bins) - 2)] + [f"≥ {bins[-2]}"],
          title="Mio. € an Firmen", frameon=False, fontsize=8, title_fontsize=8.5, loc="lower right")
note(0.02, 0.135, "C", 0.42)
head(ax, "C  Wo die geförderten Firmen sitzen",
     "Bundesförderung an Unternehmen je Kreis, Projektstart 2019–26 – Klick filtert die Leads", y=1.0)

# D two donuts: R&D spending by sector, Thuringia vs Germany
tot = sr.groupby("region").rd_mio_eur.sum()
for k, reg in enumerate(["Thüringen", "Deutschland"]):
    ax = fig.add_axes([0.47 + k * 0.25, 0.43, 0.22, 0.26])
    d = sr[sr.region == reg]
    ax.pie(d.rd_mio_eur, colors=[SC[x] for x in d.sektor], startangle=90, counterclock=False,
           wedgeprops=dict(width=0.38, edgecolor="white", linewidth=2),
           labels=[f"{de(a)} %" for a in d.anteil_pct], labeldistance=1.13,
           textprops=dict(fontsize=10, fontweight="bold", color=TXT))
    total = tot[reg]
    ax.text(0, 0.12, reg, ha="center", fontsize=10.5, fontweight="bold", color=TXT)
    ax.text(0, -0.12, f"{de(total)} Mio. €" if total < 10_000 else f"{de(total/1000,1)} Mrd. €",
            ha="center", fontsize=12, color=TXT)
    ax.text(0, -0.32, "F&E gesamt", ha="center", fontsize=8.5, color=TXT2)
    if k == 0:
        head(ax, f"D  Wer forscht? F&E-Ausgaben nach Sektor, {sy}",
             f"Firmen-F&E je Einwohner: Thüringen {de(bus.loc['Thüringen','eur_je_einwohner'])} € · "
             f"Bund {de(bus.loc['Deutschland','eur_je_einwohner'])} €", y=1.08)
fig.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in SC.values()], list(SC), ncol=3, frameon=False,
           loc="lower left", bbox_to_anchor=(0.5, 0.40), fontsize=9)
note(0.5, 0.41, "D", 0.47)

# B share per programme
ax = fig.add_axes([0.62, 0.165, 0.35, 0.175])
s3 = sh.iloc[::-1].reset_index(drop=True)
ax.barh(s3.programm, s3.th_anteil_pct, color=[COL[e] for e in s3.ebene], height=0.6, edgecolor="white")
pshare = s3.bevoelkerungsanteil_pct.iloc[0]
ax.axvline(pshare, color=TXT, lw=1)
ax.text(pshare + 0.1, -1.0, f"Bevölkerungsanteil {de(pshare,1)} %", fontsize=8)
for i, v in enumerate(s3.th_anteil_pct):
    ax.text(v + 0.12, i, f"{de(v,1)} %", va="center", fontsize=8.5, color=TXT2)
ax.set_xlim(0, s3.th_anteil_pct.max() * 1.2); ax.set_ylim(-1.3, len(s3) - 0.4)
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in COL.values()], list(COL), frameon=False, fontsize=8,
          loc="lower right")
note(0.5, 0.135, "B", 0.47)
head(ax, "B  Thüringens Anteil je Programm (in %)",
     "Stark bei EFRE, ZIM und KMU-innovativ – schwach bei Forschungszulage und Horizon Europe")

fig.text(0.02, 0.04, "Hinweise zu den Kacheln: (1) " + NOTE["kpi1"][1] + ". (2) " + NOTE["kpi2"][1] + ". (3) "
         + NOTE["kpi3"][1] + ". (4) " + NOTE["kpi4"][1] + ".", fontsize=6.8, color="#7a7a7a", wrap=True)
fig.text(0.02, 0.008, "Alle Quellen: Förderkatalog des Bundes, CORDIS, RIS-Monitoring Thüringen (TAB-Daten), BT-Drs. 20/13977 "
         "& 21/7999, Kohesio, Eurostat rd_e_gerdreg, BuFI. Firmen = Empfänger mit Unternehmens-Rechtsform. "
         "Details & Limitationen: research/data_analysis.md", fontsize=7.5, color=TXT2)
fig.savefig(OUT / "zielbild_dashboard.png", facecolor="white")
