"""
Glasbox - one combined dataset of R&D/innovation funding flows: EU, Bund, Land.

Output (Tableau-ready, long format, one row = programme x Land x year):
  data/processed/funding_flows.csv        the combined fact table
  data/processed/dim_laender.csv          Land dimension (population, R&D spending, ISO code)
  data/processed/agg_flows_th_share.csv   Thuringia's share per programme
  analysis/figures/17_th_share_by_programme.png
Run from the repo root after 01_prepare_data.py:  python analysis/03_build_funding_flows.py

IMPORTANT for analysis: `messgroesse` differs between sources (approved grant vs EU contribution vs
commitment vs tax credit vs total budget). Compare shares and per-capita values WITHIN a programme;
do not add amounts across programmes without filtering on `messgroesse`.
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import pandas as pd
import pypdf

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "processed"   # final outputs
I = ROOT / "data" / "interim"     # intermediate tables from 01_prepare_data.py
RAW = ROOT / "data" / "raw"
FIG = ROOT / "analysis" / "figures"

ISO = {"Baden-Württemberg": "DE-BW", "Bayern": "DE-BY", "Berlin": "DE-BE", "Brandenburg": "DE-BB",
       "Bremen": "DE-HB", "Hamburg": "DE-HH", "Hessen": "DE-HE", "Mecklenburg-Vorpommern": "DE-MV",
       "Niedersachsen": "DE-NI", "Nordrhein-Westfalen": "DE-NW", "Rheinland-Pfalz": "DE-RP",
       "Saarland": "DE-SL", "Sachsen": "DE-SN", "Sachsen-Anhalt": "DE-ST", "Schleswig-Holstein": "DE-SH",
       "Thüringen": "DE-TH"}
LAENDER = list(ISO)
NA_LAND = "nicht zuordenbar"

# FTS reports NUTS-2 names (spelling varies) -> Land
NUTS2_TO_LAND = {
    "Stuttgart": "Baden-Württemberg", "Karlsruhe": "Baden-Württemberg", "Freiburg": "Baden-Württemberg",
    "Tubingen": "Baden-Württemberg", "Tübingen": "Baden-Württemberg",
    "Oberbayern": "Bayern", "Niederbayern": "Bayern", "Oberpfalz": "Bayern", "Oberfranken": "Bayern",
    "Mittelfranken": "Bayern", "Unterfranken": "Bayern", "Schwaben": "Bayern",
    "Berlin": "Berlin", "Brandenburg": "Brandenburg", "Bremen": "Bremen", "Hamburg": "Hamburg",
    "Darmstadt": "Hessen", "Gießen": "Hessen", "Giessen": "Hessen", "Kassel": "Hessen",
    "Mecklenburg-Vorpommern": "Mecklenburg-Vorpommern",
    "Braunschweig": "Niedersachsen", "Hannover": "Niedersachsen", "Lüneburg": "Niedersachsen",
    "Luneburg": "Niedersachsen", "Weser-Ems": "Niedersachsen",
    "Düsseldorf": "Nordrhein-Westfalen", "Dusseldorf": "Nordrhein-Westfalen", "Köln": "Nordrhein-Westfalen",
    "Koln": "Nordrhein-Westfalen", "Münster": "Nordrhein-Westfalen", "Munster": "Nordrhein-Westfalen",
    "Detmold": "Nordrhein-Westfalen", "Arnsberg": "Nordrhein-Westfalen",
    "Koblenz": "Rheinland-Pfalz", "Trier": "Rheinland-Pfalz", "Rheinhessen-Pfalz": "Rheinland-Pfalz",
    "Saarland": "Saarland", "Dresden": "Sachsen", "Chemnitz": "Sachsen", "Leipzig": "Sachsen",
    "Sachsen": "Sachsen", "Sachsen-Anhalt": "Sachsen-Anhalt", "Schleswig-Holstein": "Schleswig-Holstein",
    "Thüringen": "Thüringen", "Thuringen": "Thüringen",
}


def de_num(s):
    return float(s.replace(".", "").replace(",", "."))


def pdf_text(path, must_contain):
    for page in pypdf.PdfReader(path).pages:
        t = page.extract_text() or ""
        if all(m in t for m in must_contain):
            return t
    raise ValueError(f"table not found in {path.name}")


def row(**kw):
    base = dict(ebene=None, programm=None, programm_gruppe=None, quelle=None, land=None, jahr=None,
                zeitraum=None, messgroesse=None, betrag_eur=None, anzahl=None, anzahl_einheit=None,
                datenebene=None)
    base.update(kw)
    return base


rows = []

# ------------------------------------------------------------------ Bund: Foerderkatalog (project level)
fk = pd.read_csv(I / "foerderkatalog_projects.csv", low_memory=False)
fk = fk[fk.fue_projekt]
fk["prog"] = fk["programm"].where(fk["programm"] != "Sonstige Bundesförderung",
                                  "Sonstige F&E-Projektförderung " + fk["ressort"])
for (prog, land, y), g in fk.groupby(["prog", "land", "start_year"]):
    rows.append(row(ebene="Bund", programm=prog, programm_gruppe="Bund – direkte Projektförderung",
                    quelle="Förderkatalog des Bundes", land=land, jahr=int(y), zeitraum=str(int(y)),
                    messgroesse="Bewilligte Zuwendung (Gesamtlaufzeit, Projektstartjahr)",
                    betrag_eur=g.foerdersumme_eur.sum(), anzahl=len(g), anzahl_einheit="Projekte",
                    datenebene="Projekt (aggregiert)"))

# ------------------------------------------------------------------ Bund: ZIM (Land table, Drs. 20/13977)
t = pdf_text(RAW / "bundestag" / "drs_20_13977_zim_laender.pdf", ["Thüringen", "bewilligte Zuwendungen"])
t = t.replace("Mecklenburg-V orpommern", "Mecklenburg-Vorpommern")
for land in LAENDER:
    m = re.search(re.escape(land) + r"\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)", t)
    for y, v in zip([2021, 2022, 2023, 2024], m.groups()):
        rows.append(row(ebene="Bund", programm="ZIM", programm_gruppe="Bund – direkte Projektförderung",
                        quelle="BT-Drs. 20/13977 (Antwort BReg, 26.11.2024)", land=land, jahr=y, zeitraum=str(y),
                        messgroesse="Bewilligte Zuwendung im Jahr", betrag_eur=de_num(v) * 1e6,
                        datenebene="Land-Tabelle"))

# ------------------------------------------------------------------ Bund: Forschungszulage (Drs. 21/7999, Tab. 15)
t = pdf_text(RAW / "bundestag" / "drs_21_7999_fzulg_evaluation.pdf", ["Tab. 15", "Festsetzungsbescheide", "Thüringen"])
for land in LAENDER + ["Nicht zuordenbar"]:
    line = next(l for l in t.splitlines() if l.startswith(land + " ") and
                not (land == "Sachsen" and l.startswith("Sachsen-Anhalt")))
    tok = line[len(land):].split()
    if land == "Nicht zuordenbar":
        amount, n = de_num(tok[-1].replace(",", ".")) * 1000, None   # "128,348" = 128.348 Tsd. EUR
    else:
        n = de_num(tok[0])
        est = 0 if tok[-2] == "." else de_num(tok[-2])
        amount = (est + de_num(tok[-1])) * 1000
    rows.append(row(ebene="Bund", programm="Forschungszulage", programm_gruppe="Bund – steuerliche Förderung",
                    quelle="BT-Drs. 21/7999, Tab. 15 (Evaluierung FZulG)",
                    land=land if land in ISO else NA_LAND, zeitraum="2020–2024",
                    messgroesse="Festgesetzte Forschungszulage (ESt + KSt), kumuliert",
                    betrag_eur=amount, anzahl=n, anzahl_einheit="Festsetzungsbescheide (≈ Unternehmen)",
                    datenebene="Land-Tabelle"))

# ------------------------------------------------------------------ EU: Horizon Europe / EIC (CORDIS)
co = pd.read_csv(I / "cordis_he_de_participants.csv", low_memory=False)
co["prog"] = co["programm"].replace({"Horizon Europe – ERC": "Horizon Europe (ohne EIC)",
                                     "Horizon Europe – MSCA": "Horizon Europe (ohne EIC)",
                                     "Horizon Europe (übrige)": "Horizon Europe (ohne EIC)",
                                     "Horizon Europe – EIC": "EIC Pathfinder/Transition"})
co["land"] = co["land"].fillna(NA_LAND)
for (prog, land, y), g in co.groupby(["prog", "land", "start_year"]):
    rows.append(row(ebene="EU", programm=prog, programm_gruppe="EU – direkte Förderung (Brüssel)",
                    quelle="CORDIS Horizon Europe", land=land, jahr=int(y), zeitraum=str(int(y)),
                    messgroesse="EU-Beitrag je Teilnahme (Projektstartjahr)",
                    betrag_eur=g.ec_contribution_eur.sum(), anzahl=len(g), anzahl_einheit="Teilnahmen",
                    datenebene="Projekt (aggregiert)"))

# ------------------------------------------------------------------ EU: LIFE + Innovation Fund (FTS)
ft = pd.read_csv(I / "fts_life_innovationfund.csv", low_memory=False)
ft = ft[(ft.country == "Germany") & (ft.beneficiary_type != "Private Persons")]
ft["land"] = ft["nuts2_name"].map(NUTS2_TO_LAND).fillna(NA_LAND)
for (prog, land, y), g in ft.groupby(["programm", "land", "year"]):
    rows.append(row(ebene="EU", programm=prog, programm_gruppe="EU – direkte Förderung (Brüssel)",
                    quelle="EU Financial Transparency System", land=land, jahr=int(y), zeitraum=str(int(y)),
                    messgroesse="Mittelbindung je Empfänger (Jahr)", betrag_eur=g.amount_eur.sum(),
                    anzahl=len(g), anzahl_einheit="Empfänger-Mittelbindungen", datenebene="Empfänger (aggregiert)"))

# ------------------------------------------------------------------ Land: EFRE/ESF R&I, all Laender (Kohesio)
ko = pd.read_csv(I / "kohesio_ri_projects.csv", low_memory=False)
ko["start_year"] = ko["start_year"].fillna(-1)
# split PO1/TO1 by EU intervention category: pure R&D projects vs. the rest (infrastructure, digital, SME, ...)
ko["efre_teil"] = ko["fue_projekt"].map({True: "EFRE F&E- & Transferprojekte", False: "EFRE übrige Innovationsförderung"})
for (teil, land, per, y), g in ko.groupby(["efre_teil", "land", "periode", "start_year"]):
    rows.append(row(ebene="Land", programm=f"{teil} {per}",
                    programm_gruppe="Land – EU-Mittel über das Land (EFRE)",
                    quelle="Kohesio (EU-Kommission)", land=land, jahr=int(y) if y > 0 else None,
                    zeitraum=str(int(y)) if y > 0 else per,
                    messgroesse="Gesamtbudget des Vorhabens (EU + Kofinanzierung)",
                    betrag_eur=g.total_budget_eur.sum(), anzahl=len(g), anzahl_einheit="Vorhaben",
                    datenebene="Projekt (aggregiert)"))

# ------------------------------------------------------------------ Land: FTI-Thueringen (RIS-Monitoring, TAB data)
# Official Thuringian monitoring factsheet (LEG Thueringen / TMWLLR, data TAB 04/2026), projects starting 2023-2025.
# FTI-Thueringen is largely EFRE-co-financed -> OVERLAPS with the Kohesio rows above (do not add the two).
ris_path = RAW / "thueringen" / "ris_monitoring_fue_2023_2025.pdf"
t = "\n".join((p.extract_text() or "") for p in pypdf.PdfReader(ris_path).pages)
n_line = re.search(r"\nFuE-Projekte ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)\s*\n", t).groups()
e_line = re.search(r"Förderzuschüsse \[€\] ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)", t).groups()
assert abs(de_num(e_line[-1]) - sum(de_num(x) for x in e_line[:-1])) < 10, "RIS table parse check failed"  # source total has 1 EUR rounding
for name, n, e in zip(["TECHNOLOGIE (FuE-Vorhaben)", "PERSONEN (Forschungsgruppen)",
                       "TRANSFER (get started 2gether)", "FORSCHUNG (RIS-relevante Vorhaben)"], n_line, e_line):
    rows.append(row(ebene="Land", programm=f"FTI-Thüringen {name}",
                    programm_gruppe="Land – Landesprogramm FTI-Thüringen (überschneidet sich mit EFRE)",
                    quelle="RIS-Monitoring FuE-Aktivitäten 2023–2025 (LEG Thüringen, Daten TAB 04/2026)",
                    land="Thüringen", zeitraum="2023–2025",
                    messgroesse="Bewilligte Förderzuschüsse (Projektbeginn 2023–2025)",
                    betrag_eur=de_num(e), anzahl=int(de_num(n)), anzahl_einheit="FuE-Projekte",
                    datenebene="Programm-Tabelle (nur Thüringen)"))
# detail table: FTI-Thueringen by organisation type (Tab. 3 of the factsheet)
blk = t[t.index("FTI-Thüringen - FuE-Projekte"):t.index("Bundesprogramme 259")]
org = [dict(organisationstyp=m.group(1), akteure=int(m.group(2)), projekte=int(m.group(3)),
            zuschuesse_eur=de_num(m.group(4)))
       for m in re.finditer(r"\n(Unternehmen|Hochschulen|Forschungsinstitute) (\d+) (\d+) ([\d.]+)", blk)]
pd.DataFrame(org).assign(programm="FTI-Thüringen (alle Richtlinien)", zeitraum="2023–2025") \
    .to_csv(I / "th_fti_by_org_type.csv", index=False, encoding="utf-8-sig")

ff = pd.DataFrame(rows)
ff["land_iso"] = ff["land"].map(ISO)
ff["ist_thueringen"] = ff["land"].eq("Thüringen")
ff["jahr"] = ff["jahr"].astype("Int64")
ff["anzahl"] = ff["anzahl"].astype("Int64")
ff["betrag_eur"] = ff["betrag_eur"].round(2)
ff.to_csv(D / "funding_flows.csv", index=False, encoding="utf-8-sig")  # BOM: Excel/Tableau read umlauts

# ------------------------------------------------------------------ Land dimension
pop = pd.read_csv(I / "population_land.csv").set_index("land")["population"]
rd = pd.read_csv(I / "rd_by_land.csv")
rd24 = rd[rd.year == rd.year.max()].set_index("land")["rd_mio_eur"]
dim = pd.DataFrame({"land": LAENDER})
dim["land_iso"] = dim.land.map(ISO)
dim["einwohner"] = dim.land.map(pop)
dim["fue_ausgaben_mio_eur_2024"] = dim.land.map(rd24)
dim["ost_west"] = dim.land.map(lambda l: "Ost" if l in {"Berlin", "Brandenburg", "Mecklenburg-Vorpommern",
                                                         "Sachsen", "Sachsen-Anhalt", "Thüringen"} else "West")
dim.to_csv(D / "dim_laender.csv", index=False, encoding="utf-8-sig")

# ------------------------------------------------------------------ Thuringia's share per programme
th_pop_share = pop["Thüringen"] / pop["Deutschland"] * 100
th_rd_share = rd24["Thüringen"] / rd24["Deutschland"] * 100
grp = ff[~ff.programm_gruppe.str.contains("FTI-Thüringen")].copy()  # Thuringia-only data: no share possible
grp["periode"] = grp.groupby("programm")["zeitraum"].transform(
    lambda z: z.iloc[0] if z.nunique() == 1 else f"{z.min()}–{z.max()}")
grp.loc[grp.ebene == "Land", "periode"] = grp.loc[grp.ebene == "Land", "programm"].str[-9:]  # programme period
summary = grp.groupby(["ebene", "programm", "periode", "messgroesse"]).apply(
    lambda g: pd.Series({"deutschland_eur": g.betrag_eur.sum(),
                         "thueringen_eur": g.loc[g.ist_thueringen, "betrag_eur"].sum(),
                         "nicht_zuordenbar_eur": g.loc[g.land == NA_LAND, "betrag_eur"].sum()}),
    include_groups=False).reset_index()
summary["th_anteil_pct"] = summary.thueringen_eur / (summary.deutschland_eur - summary.nicht_zuordenbar_eur) * 100
summary["th_eur_je_einwohner"] = summary.thueringen_eur / pop["Thüringen"]
summary["de_eur_je_einwohner"] = (summary.deutschland_eur - summary.nicht_zuordenbar_eur) / pop["Deutschland"]
summary["th_index_einwohner"] = summary.th_eur_je_einwohner / summary.de_eur_je_einwohner * 100
summary = summary.sort_values("th_anteil_pct", ascending=False)
summary.to_csv(D / "agg_flows_th_share.csv", index=False, encoding="utf-8-sig")

pd.set_option("display.width", 220)
print(summary[["ebene", "programm", "periode", "deutschland_eur", "thueringen_eur", "th_anteil_pct"]]
      .assign(deutschland_eur=lambda x: (x.deutschland_eur / 1e6).round(1),
              thueringen_eur=lambda x: (x.thueringen_eur / 1e6).round(1), th_anteil_pct=lambda x: x.th_anteil_pct.round(2))
      .to_string(index=False))
print(f"TH population share {th_pop_share:.2f} %, R&D share {th_rd_share:.2f} %")
print("rows", len(ff))

# ------------------------------------------------------------------ chart: TH share per programme
C1, C2, GREY, TXT, TXT2, GRID = "#257de0", "#f47230", "#c9c9c9", "#191919", "#666666", "#e6e6e6"
de = lambda x, d=1: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
sm = summary[summary.programm.isin(["ZIM", "EFRE F&E- & Transferprojekte 2021–2027", "Forschungszulage", "KMU-innovativ", "Energieforschung (BMWE)",
                                     "Energieforschung (BMFTR)", "IGF (Gemeinschaftsforschung)",
                                     "Horizon Europe (ohne EIC)", "EIC Accelerator", "EIC Pathfinder/Transition",
                                     "LIFE", "Innovation Fund"])].sort_values("th_anteil_pct")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": GRID, "xtick.color": TXT2, "ytick.color": TXT2,
                     "figure.dpi": 150, "savefig.bbox": "tight", "savefig.facecolor": "white"})
fig, ax = plt.subplots(figsize=(9, 5.4))
C3 = "#00b894"
cols = [{"Bund": C1, "EU": C2, "Land": C3}[e] for e in sm.ebene]
ax.barh([f"{p}  ({z})" for p, z in zip(sm.programm, sm.periode)], sm.th_anteil_pct, color=cols, height=0.62,
        edgecolor="white")
for i, v in enumerate(sm.th_anteil_pct):
    ax.text(v + 0.08, i, de(v) + " %", va="center", fontsize=8.5, color=TXT2,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.5), zorder=4)
ax.axvline(th_pop_share, color=TXT, lw=1)
ax.text(th_pop_share + 0.05, len(sm) - 0.45, f"Bevölkerungsanteil {de(th_pop_share)} %", fontsize=8.5, color=TXT)
ax.axvline(th_rd_share, color=TXT2, lw=1, ls=(0, (1, 2)))
ax.text(th_rd_share + 0.05, -0.75, f"Anteil an F&E-Ausgaben {de(th_rd_share)} %", fontsize=8.5, color=TXT2)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 0) + " %"))
ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
ax.set_xlim(0, sm.th_anteil_pct.max() * 1.18); ax.set_ylim(-1.2, len(sm) - 0.2)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in (C1, C2, C3)],
          labels=["Bund", "EU", "Land (EFRE)"], frameon=False, loc="lower right", fontsize=9)
ax.set_title("Welcher Anteil der Fördermittel geht nach Thüringen?", loc="left", fontsize=12.5,
             fontweight="bold", color=TXT, pad=22)
ax.text(0, 1.02, "Thüringer Anteil je Programm – stark bei EFRE, ZIM und KMU-innovativ, schwach bei Forschungszulage und Horizon Europe",
        transform=ax.transAxes, fontsize=9.5, color=TXT2)
fig.text(0.01, -0.02, "Quelle: Förderkatalog, BT-Drs. 20/13977 (ZIM), BT-Drs. 21/7999 (FZul), CORDIS, EU-FTS; "
         "Kohesio; Eurostat. Anteil ohne nicht zuordenbare Beträge.", fontsize=7.5, color=TXT2)
fig.savefig(FIG / "17_th_share_by_programme.png")

# ------------------------------------------------------------------ chart: EFRE R&I per inhabitant by Land
ef = ff[ff.programm.str.startswith("EFRE F&E- & Transferprojekte") & (ff.land != NA_LAND)].groupby("land").betrag_eur.sum()
ef = (ef / ef.index.map(pop)).sort_values()
fig, ax = plt.subplots(figsize=(8, 6))
ax.barh(ef.index, ef.values, color=[C3 if l == "Thüringen" else GREY for l in ef.index], height=0.62, edgecolor="white")
for i, (l, v) in enumerate(ef.items()):
    ax.text(v + ef.max() * 0.01, i, de(v, 0) + " €", va="center", fontsize=8.5,
            color=TXT if l == "Thüringen" else TXT2, fontweight="bold" if l == "Thüringen" else "normal")
ax.set_xlim(0, ef.max() * 1.15); ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_xlabel("€ Gesamtbudget je Einwohner (EU + nationale Kofinanzierung), Förderperioden 2014–20 und 2021–27")
ax.set_title("EU-Regionalförderung (EFRE) für F&E- und Transferprojekte je Einwohner", loc="left", fontsize=12.5,
             fontweight="bold", color=TXT, pad=22)
ax.text(0, 1.02, "F&E- und Transferprojekte (EU-Kat. 009–012, 028–030 bzw. 002, 060–062, 064–065); Osten erhält höhere EU-Quoten",
        transform=ax.transAxes, fontsize=9.5, color=TXT2)
fig.text(0.01, -0.02, "Quelle: Kohesio (EU-Kommission), Abruf 27.11.2026; Eurostat. 2021–27 noch im Aufbau.",
         fontsize=7.5, color=TXT2)
fig.savefig(FIG / "18_efre_ri_per_capita.png")
print(ef.round(0).to_dict())
