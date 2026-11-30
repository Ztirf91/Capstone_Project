"""
Glasbox - Round 1 analysis: key figures, dashboard-ready aggregates and charts.

Input : data/interim/*.csv   (run 01_prepare_data.py first)
Output: analysis/figures/*.png      (static charts for the report / slides)
        analysis/key_figures.json   (every number quoted in research/data_analysis.md)
Run from the repo root:  python analysis/02_analysis_charts.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import pandas as pd
from matplotlib.patches import Polygon

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "processed"   # final outputs
I = ROOT / "data" / "interim"     # intermediate tables from 01_prepare_data.py
RAW = ROOT / "data" / "raw"
FIG = ROOT / "analysis" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
TODAY = pd.Timestamp("2026-11-27")

# --- palette (dataviz reference palette, validated light mode) -----------------------
C1, C2, C3, C4 = "#257de0", "#f47230", "#00b894", "#f2a600"   # categorical slots 1-4
GREY = "#c9c9c9"                                               # "rest" / context marks
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
    "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2, "text.color": TXT,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "figure.dpi": 150, "savefig.bbox": "tight", "savefig.facecolor": "white",
})
K = {}  # key figures


def de(x, d=0):
    """German number format."""
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def title(ax, t, sub=None, src=None):
    ax.set_title(t, loc="left", fontsize=12.5, fontweight="bold", color=TXT, pad=22 if sub else 10)
    if sub:
        ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9.5, color=TXT2, va="bottom")
    if src:
        ax.figure.text(0.01, -0.02, "Quelle: " + src, fontsize=7.5, color=TXT2, ha="left", va="top")


def xgrid(ax):
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v)))
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def hbar(ax, labels, values, highlight=None, fmt=lambda v: de(v), color=C1):
    cols = [color if (highlight is None or l == highlight) else GREY for l in labels]
    ax.barh(labels, values, color=cols, height=0.62, edgecolor="white", linewidth=1)
    m = max(values)
    for i, v in enumerate(values):
        ax.text(v + m * 0.01, i, fmt(v), va="center", fontsize=8.5,
                color=TXT if labels[i] == highlight else TXT2,
                fontweight="bold" if labels[i] == highlight else "normal")
    ax.set_xlim(0, m * 1.15)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    xgrid(ax)


def save(fig, name):
    fig.savefig(FIG / name)
    plt.close(fig)


# --- load -------------------------------------------------------------------------
rd = pd.read_csv(I / "rd_by_land.csv")
sec = pd.read_csv(I / "rd_by_sector_de_th.csv")
pop = pd.read_csv(I / "population_land.csv").set_index("land")["population"]
fk = pd.read_csv(I / "foerderkatalog_projects.csv", low_memory=False, parse_dates=["start", "ende"])
fk = fk[fk.fue_projekt]
co = pd.read_csv(I / "cordis_he_de_participants.csv", low_memory=False)
co["city"] = co["city"].str.title()
ft = pd.read_csv(I / "fts_life_innovationfund.csv", low_memory=False)
ft = ft[ft.beneficiary_type != "Private Persons"].reset_index(drop=True)
ft["line_id"] = ft.index  # FTS unit = one beneficiary commitment line (older years carry no project id)
ko_de = pd.read_csv(I / "kohesio_ri_projects.csv", low_memory=False)      # R&I operations, all Laender
ko = ko_de[ko_de.land == "Thüringen"]
ko_all = pd.read_csv(I / "kohesio_all_by_land_objective.csv")
LAENDER = [l for l in pop.index if l != "Deutschland"]

# =====================================================================================
# 1  R&D spending (BuFI 1.1.3 + Eurostat)
# =====================================================================================
y = int(rd.year.max())
r = rd[(rd.year == y) & rd.land.isin(LAENDER)].copy()
r["eur_pc"] = r.rd_mio_eur * 1e6 / r.land.map(pop)
r = r.sort_values("rd_mio_eur")
K["rd_total_de_mio"] = float(rd[(rd.year == y) & (rd.land == "Deutschland")].rd_mio_eur.iloc[0])
K["rd_th_mio"] = float(r[r.land == "Thüringen"].rd_mio_eur.iloc[0])
K["rd_th_share_pct"] = float(r[r.land == "Thüringen"].share_of_de_pct.iloc[0])
K["rd_th_rank"] = int(r.sort_values("rd_mio_eur", ascending=False).land.tolist().index("Thüringen") + 1)
K["rd_th_eur_pc"] = float(r[r.land == "Thüringen"].eur_pc.iloc[0])
K["rd_de_eur_pc"] = K["rd_total_de_mio"] * 1e6 / pop["Deutschland"]
K["rd_year"] = y

fig, ax = plt.subplots(figsize=(8, 6))
hbar(ax, r.land.tolist(), (r.rd_mio_eur / 1000).tolist(), "Thüringen", fmt=lambda v: de(v, 1))
ax.set_xlabel("Mrd. €")
title(ax, f"F&E-Ausgaben nach Bundesland, {y}",
      f"Thüringen: {de(K['rd_th_mio']/1000,1)} Mrd. € = {de(K['rd_th_share_pct'],1)} % der deutschen F&E",
      "BMFTR Datenportal / BuFI, Tab. 1.1.3 (Destatis, Stifterverband)")
save(fig, "01_rd_by_land.png")

# index chart: Thuringia vs Germany (one axis, indexed)
base = 2015
ix = rd[rd.land.isin(["Deutschland", "Thüringen"]) & (rd.year >= base)].pivot(index="year", columns="land", values="rd_mio_eur")
ix = ix / ix.loc[base] * 100
fig, ax = plt.subplots(figsize=(8, 4.2))
for land, c in [("Deutschland", GREY), ("Thüringen", C1)]:
    ax.plot(ix.index, ix[land], color=c if land == "Thüringen" else "#9c9c9c", lw=2, marker="o", ms=4,
            markeredgecolor="white", markeredgewidth=1)
    ax.text(ix.index[-1] + 0.2, ix[land].iloc[-1], f"{land} {de(ix[land].iloc[-1])}", va="center", fontsize=9)
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_xlim(base - 0.3, ix.index[-1] + 2.6)
title(ax, f"F&E-Ausgaben: Thüringen wächst im Gleichschritt ({base} = 100)",
      "Index der F&E-Ausgaben, nominal", "BuFI Tab. 1.1.3")
K["rd_index_th"] = float(ix["Thüringen"].iloc[-1]); K["rd_index_de"] = float(ix["Deutschland"].iloc[-1])
save(fig, "02_rd_index_de_th.png")

# sector split DE vs TH (100 % stacked)
sy = int(sec[(sec.region == "Thüringen") & (sec.sector == "Wirtschaft")].year.max())
s = sec[sec.year == sy].pivot_table(index="region", columns="sector", values="rd_mio_eur")
s["Staat & Sonstige"] = s["Staat (außeruniv. Forschung)"] + s.get("Private Org. ohne Erwerbszweck", 0).fillna(0)
s = s[["Wirtschaft", "Hochschulen", "Staat & Sonstige"]]
sh = s.div(s.sum(axis=1), axis=0) * 100
K["rd_sector_year"] = sy
K["rd_business_share_de"] = float(sh.loc["Deutschland", "Wirtschaft"])
K["rd_business_share_th"] = float(sh.loc["Thüringen", "Wirtschaft"])
K["rd_business_th_mio"] = float(s.loc["Thüringen", "Wirtschaft"])
fig, ax = plt.subplots(figsize=(8, 2.8))
left = pd.Series(0.0, index=sh.index)
for col, c in zip(sh.columns, [C1, C2, C3]):
    ax.barh(sh.index, sh[col], left=left, color=c, height=0.55, edgecolor="white", linewidth=2, label=col)
    for reg in sh.index:
        ax.text(left[reg] + sh.loc[reg, col] / 2, reg, f"{de(sh.loc[reg, col])} %", ha="center",
                va="center", fontsize=9, color="white" if col == "Wirtschaft" else TXT)
    left += sh[col]
ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xticks([])
ax.spines[["left", "bottom"]].set_visible(False); ax.tick_params(axis="y", length=0)
ax.legend(ncol=3, frameon=False, loc="upper left", bbox_to_anchor=(0, -0.02), fontsize=9)
title(ax, f"Wer forscht? Anteil an den F&E-Ausgaben, {sy}",
      "In Thüringen trägt die Wirtschaft deutlich weniger – KMU-Struktur, wenige Konzernzentralen",
      "Eurostat rd_e_gerdreg (NUTS DEG)")
save(fig, "03_rd_sector_share.png")

# =====================================================================================
# 2  Federal project funding (Foerderkatalog, R&D project lines, start 2019-2026)
# =====================================================================================
K["fk_projects"] = int(len(fk)); K["fk_bn"] = fk.foerdersumme_eur.sum() / 1e9
K["fk_median"] = float(fk.foerdersumme_eur.median())

g = fk.groupby("land").agg(projekte=("fkz", "size"), mio_eur=("foerdersumme_eur", lambda x: x.sum() / 1e6))
firm = fk[fk.recipient_type == "Unternehmen"].groupby("land").foerdersumme_eur.sum() / 1e6
g["mio_eur_unternehmen"] = firm
g["eur_pro_kopf"] = g.mio_eur * 1e6 / g.index.map(pop)
g["anteil_unternehmen_pct"] = g.mio_eur_unternehmen / g.mio_eur * 100
g = g.reset_index()
th = g[g.land == "Thüringen"].iloc[0]
K.update(fk_th_projects=int(th.projekte), fk_th_mio=float(th.mio_eur), fk_th_eur_pc=float(th.eur_pro_kopf),
         fk_de_eur_pc=float(K["fk_bn"] * 1e9 / pop["Deutschland"]),
         fk_th_firm_share=float(th.anteil_unternehmen_pct),
         fk_th_rank_pc=int(g.sort_values("eur_pro_kopf", ascending=False).land.tolist().index("Thüringen") + 1))

gg = g.sort_values("eur_pro_kopf")
fig, ax = plt.subplots(figsize=(8, 6))
hbar(ax, gg.land.tolist(), gg.eur_pro_kopf.tolist(), "Thüringen", fmt=lambda v: de(v) + " €")
ax.set_xlabel("€ Bundes-Projektförderung je Einwohner (Projektstart 2019–2026)")
title(ax, "Bundesförderung für F&E-Projekte je Einwohner",
      f"Thüringen Rang {K['fk_th_rank_pc']} von 16 – vor allem dank Jena",
      "Förderkatalog des Bundes (Export 27.11.2026); Eurostat demo_r_d2jan")
save(fig, "04_bund_per_capita.png")

# choropleth Germany
gj = json.load(open(RAW / "geo" / "bundeslaender.geojson", encoding="utf-8"))
vals = g.set_index("land").eur_pro_kopf
bins = [0, 400, 500, 600, 800, 1200, 2000, 99999]
def colour(v):
    for i in range(len(bins) - 1):
        if v < bins[i + 1]:
            return SEQ[i]
    return SEQ[-1]
fig, ax = plt.subplots(figsize=(6.5, 8))
for f in gj["features"]:
    name = f["properties"]["name"]
    geom = f["geometry"]
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for poly in polys:
        ax.add_patch(Polygon(poly[0], closed=True, facecolor=colour(vals.get(name, 0)),
                             edgecolor="white", linewidth=1.2 if name != "Thüringen" else 2.4))
    if name == "Thüringen":
        for poly in polys:
            ax.add_patch(Polygon(poly[0], closed=True, fill=False, edgecolor=TXT, linewidth=1.6))
ax.text(11.0, 50.75, f"Thüringen\n{de(vals['Thüringen'])} €", ha="center", fontsize=8.5, fontweight="bold")
ax.autoscale(); ax.set_aspect(1.5); ax.axis("off")
handles = [plt.Rectangle((0, 0), 1, 1, color=SEQ[i]) for i in range(len(bins) - 1)]
labs = [f"{de(bins[i])}–{de(bins[i+1])} €" for i in range(len(bins) - 2)] + [f"≥ {de(bins[-2])} €"]
ax.legend(handles, labs, title="€ je Einwohner", frameon=False, loc="lower left", fontsize=8, title_fontsize=8.5,
          bbox_to_anchor=(-0.05, 0))
title(ax, "Bundes-F&E-Projektförderung je Einwohner", "Projektstart 2019–2026, Ort der ausführenden Stelle",
      "Förderkatalog des Bundes; Eurostat; Karte: deutschlandGeoJSON (GADM-basiert)")
save(fig, "05_map_bund_per_capita.png")

# by start year
yr = fk.groupby("start_year").agg(projekte=("fkz", "size"), mrd_eur=("foerdersumme_eur", lambda x: x.sum() / 1e9)).reset_index()
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.bar(yr.start_year, yr.mrd_eur, color=[C1 if y_ < 2025 else "#9dc8f7" for y_ in yr.start_year], width=0.62,
       edgecolor="white")
for x_, v in zip(yr.start_year, yr.mrd_eur):
    ax.text(x_, v + 0.15, de(v, 1), ha="center", fontsize=8.5, color=TXT2)
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True); ax.set_ylabel("Mrd. €")
title(ax, "Bewilligte Bundes-F&E-Projektförderung nach Projektstartjahr",
      "2025/26 heller: Meldeverzug (≥ 60 Tage) und laufende Bewilligungen – noch nicht vollständig",
      "Förderkatalog des Bundes")
save(fig, "06_bund_by_year.png")
K["fk_bn_by_year"] = dict(zip(yr.start_year.astype(int).astype(str), yr.mrd_eur.round(2)))

# recipient type DE vs TH
TYPES = ["Unternehmen", "Hochschule", "Forschungseinrichtung"]
def rt(df):
    t = df.groupby("recipient_type").foerdersumme_eur.sum()
    out = {k: t.get(k, 0) for k in TYPES}
    out["Sonstige"] = t.sum() - sum(out.values())
    return pd.Series(out) / t.sum() * 100
rtab = pd.DataFrame({"Deutschland": rt(fk), "Thüringen": rt(fk[fk.land == "Thüringen"])}).T
K["fk_firm_share_de"] = float(rtab.loc["Deutschland", "Unternehmen"])
fig, ax = plt.subplots(figsize=(8, 2.8))
left = pd.Series(0.0, index=rtab.index)
for col, c in zip(rtab.columns, [C1, C2, C3, C4]):
    ax.barh(rtab.index, rtab[col], left=left, color=c, height=0.55, edgecolor="white", linewidth=2, label=col)
    for reg in rtab.index:
        if rtab.loc[reg, col] > 7:
            ax.text(left[reg] + rtab.loc[reg, col] / 2, reg, f"{de(rtab.loc[reg, col])} %", ha="center",
                    va="center", fontsize=9, color="white" if col == "Unternehmen" else TXT)
    left += rtab[col]
ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xticks([])
ax.spines[["left", "bottom"]].set_visible(False); ax.tick_params(axis="y", length=0)
ax.legend(ncol=4, frameon=False, loc="upper left", bbox_to_anchor=(0, -0.02), fontsize=9)
title(ax, "Wer bekommt die Bundes-Projektförderung? (Anteil am Volumen)",
      "Unternehmen = Kernzielgruppe einer Förderberatung", "Förderkatalog; Empfängertyp per Rechtsform-Regel klassifiziert")
save(fig, "07_bund_recipient_type.png")

# repeat recipients (firms)
firms = fk[fk.recipient_type == "Unternehmen"].groupby("recipient_id").size()
bucket = pd.cut(firms, [0, 1, 2, 4, 9, 10_000], labels=["1", "2", "3–4", "5–9", "10+"])
rep = pd.DataFrame({"anteil_firmen_pct": bucket.value_counts(normalize=True).sort_index() * 100,
                    "anteil_projekte_pct": firms.groupby(bucket, observed=False).sum() / firms.sum() * 100})
rep.index.name = "projekte_je_firma"
K.update(fk_firms=int(len(firms)), fk_firms_repeat_pct=float((firms >= 2).mean() * 100),
         fk_projects_by_repeat_pct=float(firms[firms >= 2].sum() / firms.sum() * 100))
fig, ax = plt.subplots(figsize=(8, 3.8))
x = range(len(rep))
ax.bar([i - 0.17 for i in x], rep.anteil_firmen_pct, width=0.32, color=GREY, label="Anteil der Firmen", edgecolor="white")
ax.bar([i + 0.17 for i in x], rep.anteil_projekte_pct, width=0.32, color=C1, label="Anteil der Projekte", edgecolor="white")
for i, (a, b) in enumerate(zip(rep.anteil_firmen_pct, rep.anteil_projekte_pct)):
    ax.text(i - 0.17, a + 1, f"{de(a)} %", ha="center", fontsize=8, color=TXT2)
    ax.text(i + 0.17, b + 1, f"{de(b)} %", ha="center", fontsize=8, color=TXT)
ax.set_xticks(list(x)); ax.set_xticklabels(rep.index); ax.set_xlabel("Bundes-F&E-Projekte je Unternehmen (2019–2026)")
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True); ax.set_ylabel("%")
ax.legend(frameon=False, fontsize=9)
title(ax, "Förderung ist ein Wiederholungsgeschäft",
      f"{de(K['fk_firms_repeat_pct'])} % der Firmen haben ≥ 2 Projekte – sie stellen {de(K['fk_projects_by_repeat_pct'])} % aller Firmenprojekte",
      "Förderkatalog; Firmen über gehashten Empfängernamen gezählt")
save(fig, "08_repeat_firms.png")

# follow-on leads: firm projects ending in the next 12 months
end = fk[(fk.ende >= TODAY) & (fk.ende < TODAY + pd.DateOffset(months=12)) & (fk.recipient_type == "Unternehmen")]
leads = end.groupby("land").agg(projekte=("fkz", "size"), firmen=("recipient_id", "nunique"),
                                mio_eur=("foerdersumme_eur", lambda x: x.sum() / 1e6)).reset_index().sort_values("firmen")
K.update(leads_projects=int(len(end)), leads_firms=int(end.recipient_id.nunique()),
         leads_th_firms=int(end[end.land == "Thüringen"].recipient_id.nunique()))
fig, ax = plt.subplots(figsize=(8, 6))
hbar(ax, leads.land.tolist(), leads.firmen.tolist(), "Thüringen", color=C2)
ax.set_xlabel("Unternehmen, deren Bundes-F&E-Projekt bis Nov. 2027 endet")
title(ax, "Anschluss-Leads: Firmen mit auslaufendem Förderprojekt",
      f"{de(K['leads_firms'])} Firmen bundesweit, davon {K['leads_th_firms']} in Thüringen – Bedarf für das nächste Projekt",
      "Förderkatalog (Laufzeitende 27.11.2026–26.11.2027)")
save(fig, "09_leads_ending.png")

# Projekttraeger
pt = fk.groupby("projekttraeger").agg(projekte=("fkz", "size"), mrd_eur=("foerdersumme_eur", lambda x: x.sum() / 1e9)).reset_index()
top = pt.sort_values("mrd_eur", ascending=False).head(8).sort_values("mrd_eur")
fig, ax = plt.subplots(figsize=(8, 4))
hbar(ax, top.projekttraeger.tolist(), top.mrd_eur.tolist(), None, fmt=lambda v: de(v, 1) + " Mrd.")
title(ax, "Wer verwaltet das Geld? Top-8 Projektträger", "Bundes-F&E-Projektförderung, Projektstart 2019–2026",
      "Förderkatalog")
save(fig, "10_projekttraeger.png")
K["pt_top3"] = pt.sort_values("mrd_eur", ascending=False).head(3).set_index("projekttraeger").mrd_eur.round(1).to_dict()

# =====================================================================================
# 3  Programme view - only programmes with project-level data
# =====================================================================================
def prog_row(name, src, period, df, amount, pid):
    return {"programm": name, "quelle": src, "zeitraum": period, "projekte": int(df[pid].nunique()),
            "mio_eur": float(df[amount].sum() / 1e6), "median_eur": float(df.groupby(pid)[amount].sum().median())}
rows = []
for p_ in ["Energieforschung (BMWE)", "Energieforschung (BMFTR)", "KMU-innovativ", "IGF (Gemeinschaftsforschung)"]:
    rows.append(prog_row(p_, "Förderkatalog", "Start 2019–26", fk[fk.programm == p_], "foerdersumme_eur", "fkz"))
rows.append(prog_row("Horizon Europe (DE-Teilnahmen)", "CORDIS", "2021–26", co, "ec_contribution_eur", "projectID"))
rows.append(prog_row("EIC Accelerator (DE)", "CORDIS", "2021–26", co[co.programm == "EIC Accelerator"], "ec_contribution_eur", "projectID"))
rows.append(prog_row("EIC Pathfinder/Transition (DE)", "CORDIS", "2021–26", co[co.programm == "Horizon Europe – EIC"], "ec_contribution_eur", "projectID"))
ftd = ft[ft.country == "Germany"]
rows.append(prog_row("LIFE (DE-Empfänger)", "FTS", "Mittelbindung 2021–25", ftd[ftd.programm == "LIFE"], "amount_eur", "line_id"))
rows.append(prog_row("Innovation Fund (DE-Empfänger)", "FTS", "Mittelbindung 2021–25", ftd[ftd.programm == "Innovation Fund"], "amount_eur", "line_id"))
kr = ko[ko.fue_innovation & (ko.periode == "2021–2027")]
rows.append(prog_row("EFRE Thüringen – F&E/Innovation (PO1)", "Kohesio", "2021–27 bisher", kr, "total_budget_eur", "item"))
pv = pd.DataFrame(rows)
K["programmes"] = pv.round(1).to_dict(orient="records")

pvs = pv.sort_values("mio_eur")
lab = [f"{a}  ·  {b}" for a, b in zip(pvs.programm, pvs.zeitraum)]
fig, ax = plt.subplots(figsize=(9, 5))
hbar(ax, lab, pvs.mio_eur.tolist(), None, fmt=lambda v: de(v) + " Mio. €")
ax.set_xlabel("Mio. € (Zeiträume und Messbegriffe unterscheiden sich – siehe Limitationen)")
title(ax, "Fördervolumen der Programme, zu denen es Projektdaten gibt",
      "Deutschland bzw. Thüringen; ZIM und Forschungszulage nur als Ländersummen (Grafik 17); DBU, UIP, Eurostars fehlen",
      "Förderkatalog, CORDIS, EU-FTS, Kohesio")
save(fig, "11_programme_volume.png")

pvm = pv.sort_values("median_eur")
fig, ax = plt.subplots(figsize=(9, 5))
ax.scatter(pvm.median_eur, range(len(pvm)), s=70, color=C1, edgecolor="white", linewidth=2, zorder=3)
for i, (v, n) in enumerate(zip(pvm.median_eur, pvm.projekte)):
    ax.text(v * 1.15, i, f"{de(v/1000)} T€  (n = {de(n)})", va="center", fontsize=8.5, color=TXT2)
ax.set_xscale("log"); ax.set_yticks(range(len(pvm)))
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
    lambda v, _: f"{de(v/1e6)} Mio. €" if v >= 1e6 else f"{de(v/1e3)} T€")); ax.set_yticklabels(pvm.programm)
ax.set_xlim(pvm.median_eur.min() / 2, pvm.median_eur.max() * 6)
ax.xaxis.grid(True, color=GRID, lw=0.8, which="major"); ax.set_axisbelow(True)
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
ax.set_xlabel("Median-Zuwendung je Projekt bzw. Teilnahme (log. Skala)")
title(ax, "Typische Projektgröße je Programm", "Entscheidend für Erfolgshonorar und Aufwand je Antrag",
      "Förderkatalog, CORDIS, EU-FTS, Kohesio")
save(fig, "12_programme_median.png")

# =====================================================================================
# 4  EU level: Horizon per capita by Land; LIFE & Innovation Fund by country
# =====================================================================================
h = co.groupby("land").agg(teilnahmen=("projectID", "size"), mio_eur=("ec_contribution_eur", lambda x: x.sum() / 1e6),
                           mio_eur_kmu=("ec_contribution_eur", lambda x: x[co.loc[x.index, "sme"]].sum() / 1e6)).reset_index()
h["eur_pro_kopf"] = h.mio_eur * 1e6 / h.land.map(pop)
K.update(he_de_bn=float(co.ec_contribution_eur.sum() / 1e9), he_de_projects=int(co.projectID.nunique()),
         he_de_particip=int(len(co)),
         he_firm_sme_share=float(co[co.org_type == "Unternehmen"].sme.mean() * 100),
         he_th_mio=float(h[h.land == "Thüringen"].mio_eur.iloc[0]),
         he_th_particip=int(h[h.land == "Thüringen"].teilnahmen.iloc[0]),
         he_th_eur_pc=float(h[h.land == "Thüringen"].eur_pro_kopf.iloc[0]),
         he_de_eur_pc=float(co.ec_contribution_eur.sum() / pop["Deutschland"]),
         he_th_rank_pc=int(h.sort_values("eur_pro_kopf", ascending=False).land.tolist().index("Thüringen") + 1),
         eic_acc_de=int(co[co.programm == "EIC Accelerator"].projectID.nunique()),
         eic_acc_th=int(co[(co.programm == "EIC Accelerator") & (co.land == "Thüringen")].projectID.nunique()))
hh = h.sort_values("eur_pro_kopf")
fig, ax = plt.subplots(figsize=(8, 6))
hbar(ax, hh.land.tolist(), hh.eur_pro_kopf.tolist(), "Thüringen", fmt=lambda v: de(v) + " €")
ax.set_xlabel("€ EU-Beitrag je Einwohner (Horizon Europe, alle unterzeichneten Projekte)")
title(ax, "Horizon Europe: EU-Mittel je Einwohner",
      f"Thüringen nur Rang {K['he_th_rank_pc']} – EU-Förderung ist das größte ungenutzte Potenzial",
      "CORDIS Horizon Europe (Stand 11/2026); Eurostat")
save(fig, "13_horizon_per_capita.png")

ftp = ft
cty = ftp.groupby(["programm", "country"]).amount_eur.sum().div(1e6).reset_index(name="mio_eur")
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
for ax, prog in zip(axes, ["Innovation Fund", "LIFE"]):
    t = cty[cty.programm == prog].nlargest(8, "mio_eur").sort_values("mio_eur")
    hbar(ax, t.country.tolist(), t.mio_eur.tolist(), "Germany", fmt=lambda v: de(v))
    ax.set_title(f"{prog} – Mio. € je Empfängerland", loc="left", fontsize=11, fontweight="bold")
    K[f"{prog}_de_mio"] = float(cty[(cty.programm == prog) & (cty.country == "Germany")].mio_eur.sum())
    K[f"{prog}_de_rank"] = int(cty[cty.programm == prog].sort_values("mio_eur", ascending=False).country.tolist().index("Germany") + 1)
fig.suptitle("EU-Demonstrationsprogramme: Mittelbindungen 2021–2025", x=0.01, ha="left", fontsize=12.5, fontweight="bold")
fig.text(0.01, -0.03, "Quelle: EU Financial Transparency System (FTS), Jahresdateien 2021–2025; Empfänger-Mittelbindungen ohne Privatpersonen",
         fontsize=7.5, color=TXT2)
fig.tight_layout()
save(fig, "14_life_innovationfund_country.png")

# =====================================================================================
# 5  Thuringia deep dive
# =====================================================================================
thc = fk[fk.land == "Thüringen"].groupby("gemeinde").agg(bund_mio=("foerdersumme_eur", lambda x: x.sum() / 1e6),
                                                         bund_projekte=("fkz", "size"))
hec = co[co.land == "Thüringen"].groupby("city").agg(eu_mio=("ec_contribution_eur", lambda x: x.sum() / 1e6))
city = thc.join(hec, how="outer").fillna(0)
city["gesamt_mio"] = city.bund_mio + city.eu_mio
city = city.sort_values("gesamt_mio", ascending=False)
K["th_jena_share"] = float(city.loc["Jena", "gesamt_mio"] / city.gesamt_mio.sum() * 100)
K["th_top4"] = city.head(4).gesamt_mio.round(1).to_dict()

t10 = city.head(10).iloc[::-1]
fig, ax = plt.subplots(figsize=(8, 5))
ax.barh(t10.index, t10.bund_mio, color=C1, height=0.62, edgecolor="white", linewidth=1.5, label="Bund (Förderkatalog)")
ax.barh(t10.index, t10.eu_mio, left=t10.bund_mio, color=C2, height=0.62, edgecolor="white", linewidth=1.5, label="EU (Horizon Europe)")
for i, v in enumerate(t10.gesamt_mio):
    ax.text(v + 8, i, de(v) + " Mio. €", va="center", fontsize=8.5, color=TXT2)
ax.set_xlim(0, t10.gesamt_mio.max() * 1.18); xgrid(ax); ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
ax.legend(frameon=False, fontsize=9, loc="lower right")
title(ax, "Thüringen: F&E-Projektförderung nach Standort",
      f"Jena allein: {de(K['th_jena_share'])} % – Ilmenau, Erfurt, Weimar folgen weit dahinter",
      "Förderkatalog (Start 2019–26), CORDIS Horizon Europe")
save(fig, "15_th_cities.png")

# Thuringia map: Kohesio R&I projects (points) on state outline
pts = ko[ko.fue_innovation & ko.lat.between(50, 52) & ko.lon.between(9.8, 12.8)].copy()
K.update(ko_ri_projects=int(ko.fue_innovation.sum()), ko_ri_mio=float(ko[ko.fue_innovation].total_budget_eur.sum() / 1e6),
         ko_ri_2127=int(len(kr)), ko_ri_2127_mio=float(kr.total_budget_eur.sum() / 1e6),
         ko_all=int(ko_all[ko_all.land == "Thüringen"].vorhaben.sum()), ko_ri_median=float(ko[ko.fue_innovation].total_budget_eur.median()))
fig, ax = plt.subplots(figsize=(8, 6.5))
for f in gj["features"]:
    if f["properties"]["name"] == "Thüringen":
        geom = f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            ax.add_patch(Polygon(poly[0], closed=True, facecolor="#f5f5f5", edgecolor="#9c9c9c", linewidth=1))
for per, c in [("2014–2020", GREY), ("2021–2027", C1)]:
    q = pts[pts.periode == per]
    ax.scatter(q.lon, q.lat, s=(q.total_budget_eur.clip(upper=20e6) / 1e6) * 6 + 4, color=c, alpha=0.55,
               edgecolor="white", linewidth=0.6, label=f"EFRE {per} (n = {de(len(q))})")
for name, (lo, la) in {"Jena": (11.59, 50.93), "Erfurt": (11.03, 50.98), "Ilmenau": (10.91, 50.68),
                       "Weimar": (11.33, 50.98), "Gera": (12.08, 50.88), "Nordhausen": (10.79, 51.50),
                       "Suhl": (10.69, 50.61), "Eisenach": (10.32, 50.98)}.items():
    ax.text(lo, la + 0.035, name, fontsize=8, ha="center", color=TXT)
ax.set_aspect(1.55); ax.axis("off")
ax.legend(frameon=False, fontsize=8.5, loc="lower left", title="Punktgröße = Gesamtbudget", title_fontsize=8)
title(ax, "EU-Regionalförderung (EFRE) für F&E und Innovation in Thüringen",
      "Ziel PO1 (2021–27) bzw. TO1 (2014–20); ein Punkt = ein Vorhaben",
      "Kohesio (EU-Kommission), Abruf 27.11.2026")
save(fig, "16_th_map_kohesio.png")

json.dump(K, open(ROOT / "analysis" / "key_figures.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
print(json.dumps(K, ensure_ascii=False, indent=1, default=float))
