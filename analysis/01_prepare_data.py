"""
Glasbox - Round 1 data preparation.

Reads the public raw files in data/raw/ and writes clean, Tableau-ready CSVs
to data/processed/. Run from the repo root:  python analysis/01_prepare_data.py

Sources (all public, see research/data_analysis.md for licences and limits):
  BuFI data portal (Tab. 1.1.1, 1.1.3)  - R&D spending by sector / by Land
  Eurostat rd_e_gerdreg, demo_r_d2jan    - regional R&D by sector, population
  Foerderkatalog des Bundes (CSV export) - federal project grants, start >= 2019
  CORDIS Horizon Europe (bulk CSV)       - EU projects + participants (incl. EIC)
  EU Financial Transparency System (FTS) - LIFE + Innovation Fund commitments
  Kohesio API                            - ERDF/ESF projects in Thuringia

Privacy: no person names are written to data/interim/. Recipients are kept
only as a hashed id plus an organisation type.
"""
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "interim"   # intermediate tables (re-creatable, git-ignored)
OUT.mkdir(parents=True, exist_ok=True)

NUTS1 = {
    "DE1": "Baden-Württemberg", "DE2": "Bayern", "DE3": "Berlin", "DE4": "Brandenburg",
    "DE5": "Bremen", "DE6": "Hamburg", "DE7": "Hessen", "DE8": "Mecklenburg-Vorpommern",
    "DE9": "Niedersachsen", "DEA": "Nordrhein-Westfalen", "DEB": "Rheinland-Pfalz",
    "DEC": "Saarland", "DED": "Sachsen", "DEE": "Sachsen-Anhalt",
    "DEF": "Schleswig-Holstein", "DEG": "Thüringen",
}
EAST = {"Berlin", "Brandenburg", "Mecklenburg-Vorpommern", "Sachsen", "Sachsen-Anhalt", "Thüringen"}


def de_num(s):
    """'1.234,56' -> 1234.56 ; non-numeric -> NaN"""
    s = s.astype(str).str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(s, errors="coerce")


def hid(name):
    return hashlib.sha1(str(name).strip().lower().encode("utf-8")).hexdigest()[:10]


def org_type(name):
    n = str(name).lower()
    if re.search(r"universit|hochschule|fachhochschule|technische univ|\bth\b|\bfh\b|akademie", n):
        return "Hochschule"
    if re.search(r"fraunhofer|max-planck|helmholtz|leibniz|forschungszentrum|deutsches zentrum|institut|"
                 r"forschungs", n):
        return "Forschungseinrichtung"
    if re.search(r"gmbh|\bag\b|\bkg\b|\bug\b|\bse\b|\bohg\b|e\.k\.|\bkgaa\b|\bmbh\b|gbr|limited|ltd|inc\.|"
                 r"\bb\.v\.|s\.a\.|s\.r\.l", n):
        return "Unternehmen"
    if re.search(r"stadt|gemeinde|landkreis|kreis |land |ministerium|bundesanstalt|amt\b|landesamt|"
                 r"verband|e\. ?v\.|stiftung|verein", n):
        return "Öffentlich / Verband / Verein"
    return "Sonstige / unklar"


# --------------------------------------------------------------------------- 1 R&D spending
def rd_spending():
    # BuFI Tab. 1.1.3 - R&D by Land (Mio EUR and % of GDP)
    t = pd.read_html(RAW / "bufi" / "Tabelle-1.1.3.html", encoding="utf-8",
                     thousands=".", decimal=",")[0]
    t = t.rename(columns={t.columns[0]: "land"}).iloc[1:]
    years = [c for c in t.columns if re.fullmatch(r"\d{4}", str(c))]
    shares = [c for c in t.columns if re.fullmatch(r"\d{4}\.1", str(c))]
    eur = t.melt(id_vars="land", value_vars=years, var_name="year", value_name="rd_mio_eur")
    pct = t.melt(id_vars="land", value_vars=shares, var_name="year", value_name="share_of_de_pct")
    pct["year"] = pct["year"].str[:4]
    df = eur.merge(pct, on=["land", "year"])
    df["land"] = df["land"].str.replace(r"\s*\d\)$", "", regex=True).str.strip().replace({"Insgesamt": "Deutschland"})
    df["rd_mio_eur"] = pd.to_numeric(df["rd_mio_eur"], errors="coerce")
    # share of the German total in % (parsed with decimal comma)
    df["share_of_de_pct"] = pd.to_numeric(df["share_of_de_pct"], errors="coerce")
    df["year"] = df["year"].astype(int)
    df = df[df["land"].isin(list(NUTS1.values()) + ["Deutschland"])]
    df.to_csv(OUT / "rd_by_land.csv", index=False)

    # Eurostat - sector split for DE and Thuringia (Mio EUR)
    e = pd.read_csv(RAW / "eurostat" / "rd_e_gerdreg.csv")
    e = e[(e.unit == "MIO_EUR") & (e.geo.isin(["DE", "DEG"])) & (e.TIME_PERIOD >= 2011)]
    e = e[["geo", "sectperf", "TIME_PERIOD", "OBS_VALUE"]].rename(
        columns={"sectperf": "sector", "TIME_PERIOD": "year", "OBS_VALUE": "rd_mio_eur"})
    e["region"] = e["geo"].map({"DE": "Deutschland", "DEG": "Thüringen"})
    e["sector"] = e["sector"].map({"BES": "Wirtschaft", "GOV": "Staat (außeruniv. Forschung)",
                                   "HES": "Hochschulen", "PNP": "Private Org. ohne Erwerbszweck",
                                   "TOTAL": "Gesamt"})
    e.to_csv(OUT / "rd_by_sector_de_th.csv", index=False)

    # population (for per-capita figures)
    p = pd.read_csv(RAW / "eurostat" / "demo_r_d2jan_de.csv")
    p = p[p.TIME_PERIOD == p.TIME_PERIOD.max()]
    p["land"] = p["geo"].map({**NUTS1, "DE": "Deutschland"})
    pop = p[["land", "OBS_VALUE"]].rename(columns={"OBS_VALUE": "population"})
    pop.to_csv(OUT / "population_land.csv", index=False)
    return pop


# --------------------------------------------------------------------------- 2 Foerderkatalog
def foerderkatalog():
    fk = pd.read_csv(RAW / "foekat" / "foekat_ab2019.csv", sep=";", encoding="cp1252",
                     dtype=str, keep_default_na=False)
    fk.columns = [c.replace('="', "").replace('"', "") for c in fk.columns]
    for c in fk.columns:
        fk[c] = fk[c].astype(str).str.replace(r'^="|"$', "", regex=True).str.strip()
    fk = fk.loc[:, ~fk.columns.str.startswith("Unnamed")]

    out = pd.DataFrame({
        "fkz": fk["FKZ"],
        "ressort": fk["Ressort"],
        "projekttraeger": fk["Administrierende Stelle"],
        "recipient_id": fk["Förderempfänger /Auftragnehmer"].map(hid),
        "recipient_type": fk["Förderempfänger /Auftragnehmer"].map(org_type),
        # geography = executing site (where the R&D happens)
        "gkz": fk["Gemeindekennziffer.1"].where(fk["Gemeindekennziffer.1"] != "", fk["Gemeindekennziffer"]),
        "gemeinde": fk["Stadt/Gemeinde.1"].where(fk["Stadt/Gemeinde.1"] != "", fk["Stadt/Gemeinde"]),
        "land": fk["Bundesland.1"].where(fk["Bundesland.1"] != "", fk["Bundesland"]),
        "staat": fk["Staat.1"].where(fk["Staat.1"] != "", fk["Staat"]),
        "lps_code": fk["Leistungsplansystematik"],
        "lps_text": fk["Klartext Leistungsplansystematik"],
        "thema": fk["Thema des geförderten Vorhabens"],
        "start": pd.to_datetime(fk["Laufzeit von"], format="%d.%m.%Y", errors="coerce"),
        "ende": pd.to_datetime(fk["Laufzeit bis"], format="%d.%m.%Y", errors="coerce"),
        "foerdersumme_eur": de_num(fk["Förder- / Auftragssumme (Anteil des Bundes) in EUR"]),
        "foerderprofil": fk["Förderprofil"],
    })
    out["kreis_code"] = out["gkz"].str[:5]
    out["start_year"] = out["start"].dt.year
    out["end_year"] = out["ende"].dt.year
    out["laufzeit_monate"] = ((out["ende"] - out["start"]).dt.days / 30.44).round(1)
    out["verbund"] = out["fkz"].str.contains(r"[A-Z]$", regex=True)  # joint projects end in A, B, C ...

    # programme tags we can identify reliably in this source
    thema = out["thema"]
    out["programm"] = "Sonstige Bundesförderung"
    out.loc[(out.ressort == "BMWE") & out.lps_code.str.startswith("E"), "programm"] = "Energieforschung (BMWE)"
    out.loc[(out.ressort == "BMFTR") & out.lps_code.str.startswith("E"), "programm"] = "Energieforschung (BMFTR)"
    out.loc[thema.str.contains("KMU-innovativ", case=False), "programm"] = "KMU-innovativ"
    out.loc[out.lps_code.str.startswith("QD"), "programm"] = "IGF (Gemeinschaftsforschung)"

    # R&D project funding only: drop institutional/education lines (Bund-Laender agreements,
    # Hochschulpakte, Exzellenzstrategie, non-R&D education) that are not "Projektfoerderung" in our sense
    out["fue_projekt"] = out["foerderprofil"].isin([
        "Technologie- und Innovationsförderung", "Forschung und Entwicklung zur Daseinsvorsorge",
        "Erkenntnisorientierte und programmübergreifende Grundlagenforschung"]) & (out["projekttraeger"] != "BF")
    out = out[(out.staat == "Deutschland") & (out.start_year.between(2019, 2026))]
    out.to_csv(OUT / "foerderkatalog_projects.csv", index=False)
    return out


# --------------------------------------------------------------------------- 3 CORDIS Horizon Europe
def cordis():
    p = pd.read_csv(RAW / "cordis" / "he" / "project.csv", sep=";", dtype=str,
                    usecols=["id", "acronym", "startDate", "endDate", "ecMaxContribution",
                             "topics", "fundingScheme", "masterCall", "status"])
    o = pd.read_csv(RAW / "cordis" / "he" / "organization.csv", sep=";", dtype=str,
                    usecols=["projectID", "name", "SME", "activityType", "country", "nutsCode",
                             "geolocation", "role", "ecContribution", "city"])
    o = o[o.country == "DE"].merge(p, left_on="projectID", right_on="id", how="left")
    o["ec_contribution_eur"] = pd.to_numeric(o["ecContribution"], errors="coerce")
    o["land"] = o["nutsCode"].str[:3].map(NUTS1)
    t = o["topics"].fillna("") + " " + o["masterCall"].fillna("")
    o["programm"] = "Horizon Europe (übrige)"
    o.loc[t.str.contains("HORIZON-EIC"), "programm"] = "Horizon Europe – EIC"
    o.loc[t.str.contains("HORIZON-EIC-20\\d\\d-ACCELERATOR", regex=True), "programm"] = "EIC Accelerator"
    o.loc[t.str.contains("HORIZON-ERC"), "programm"] = "Horizon Europe – ERC"
    o.loc[t.str.contains("HORIZON-MSCA"), "programm"] = "Horizon Europe – MSCA"
    o["org_type"] = o["activityType"].map({"PRC": "Unternehmen", "HES": "Hochschule",
                                           "REC": "Forschungseinrichtung", "PUB": "Öffentlich",
                                           "OTH": "Sonstige"}).fillna("Sonstige")
    o["sme"] = o["SME"].eq("true")
    o["start_year"] = pd.to_datetime(o["startDate"], errors="coerce").dt.year
    o["lat"] = pd.to_numeric(o["geolocation"].str.split(",").str[0], errors="coerce")
    o["lon"] = pd.to_numeric(o["geolocation"].str.split(",").str[1], errors="coerce")
    o["recipient_id"] = o["name"].map(hid)
    keep = ["projectID", "acronym", "programm", "fundingScheme", "role", "org_type", "sme",
            "recipient_id", "city", "nutsCode", "land", "lat", "lon", "start_year",
            "ec_contribution_eur"]
    o[keep].to_csv(OUT / "cordis_he_de_participants.csv", index=False)
    return o


# --------------------------------------------------------------------------- 4 LIFE + Innovation Fund (FTS)
def fts():
    rows = []
    for f in sorted((RAW / "fts").glob("FTS_*.xlsx")):
        d = pd.read_excel(f)
        d.columns = [c.replace("�", "'").replace("’", "'") for c in d.columns]
        m = d["Programme name"].astype(str).str.contains(r"\(LIFE\)|Innovation Fund", regex=True)
        d = d[m]
        rows.append(d)
    d = pd.concat(rows)
    amt = [c for c in d.columns if c.startswith("Beneficiary's contracted amount")][0]
    d = pd.DataFrame({
        "year": d["Year"],
        "programm": d["Programme name"].astype(str).str.contains("LIFE").map({True: "LIFE", False: "Innovation Fund"}),
        "country": d["Beneficiary country"],
        "nuts2_name": d["NUTS2"],
        "city": d["City"],
        "project_id": d["Project ID"].astype(str),
        "acronym": d["Project Acronym"],
        "beneficiary_type": d["Beneficiary type"],
        "coordinator": d["Coordinator"],
        "recipient_id": d["Name of beneficiary"].map(hid),
        "amount_eur": pd.to_numeric(d[amt], errors="coerce"),
    })
    d.to_csv(OUT / "fts_life_innovationfund.csv", index=False)
    return d


# --------------------------------------------------------------------------- 5 Kohesio (all Laender)
# Kohesio region ids (linkedopendata.eu) -> Land; files written by the Kohesio API download
KOHESIO_REGIONS = {
    "Q4390": "Baden-Württemberg", "Q4341": "Bayern", "Q33": "Berlin", "Q4391": "Brandenburg",
    "Q4392": "Bremen", "Q4393": "Hamburg", "Q4394": "Hessen", "Q4395": "Mecklenburg-Vorpommern",
    "Q4396": "Niedersachsen", "Q4402": "Nordrhein-Westfalen", "Q4401": "Rheinland-Pfalz",
    "Q4362": "Saarland", "Q4400": "Sachsen", "Q4399": "Sachsen-Anhalt", "Q4398": "Schleswig-Holstein",
    "Q4397": "Thüringen",
}


def kohesio():
    rows = []
    for q, land in KOHESIO_REGIONS.items():
        f = RAW / "kohesio" / ("kohesio_thueringen.json" if q == "Q4397" else f"kohesio_{q}.json")
        for x in json.load(open(f, encoding="utf-8")):
            obj = (x.get("objectiveIds") or [""])[0]
            coord = (x.get("coordinates") or [""])[0]
            lon, lat = (coord.split(",") + [None, None])[:2] if coord else (None, None)
            rows.append({
                "item": x["item"], "land": land, "objective": obj,
                "periode": "2021–2027" if obj.startswith("PO") else "2014–2020",
                "start": (x.get("startTimes") or [None])[0], "ende": (x.get("endTimes") or [None])[0],
                "total_budget_eur": (x.get("totalBudgets") or [""])[0],
                "eu_budget_eur": (x.get("euBudgets") or [""])[0], "lat": lat, "lon": lon,
                "titel": (x.get("labels") or [""])[0],
            })
    d = pd.DataFrame(rows)
    d["n_laender"] = d.groupby("item")["land"].transform("nunique")  # multi-region operations
    d = d.drop_duplicates("item")                                    # count each operation once
    for c in ["total_budget_eur", "eu_budget_eur"]:
        d[c] = de_num(d[c])
    d["lat"] = pd.to_numeric(d["lat"], errors="coerce")
    d["lon"] = pd.to_numeric(d["lon"], errors="coerce")
    d["fue_innovation"] = d["objective"].isin(["PO01", "TO01"])
    d["start_year"] = pd.to_datetime(d["start"], errors="coerce").dt.year
    # small overview of ALL operations (all policy objectives) for context
    d.groupby(["land", "periode", "objective"]).agg(vorhaben=("item", "size"),
                                                    gesamtbudget_eur=("total_budget_eur", "sum")) \
        .reset_index().to_csv(OUT / "kohesio_all_by_land_objective.csv", index=False)
    # project level only for R&D/innovation (PO1 / TO1)
    d = d[d.fue_innovation]
    # detail data (intervention category, beneficiaries, EU co-financing rate), fetched per operation
    det_path = RAW / "kohesio" / "kohesio_ri_details.jsonl"
    if det_path.exists():
        det = pd.DataFrame([json.loads(l) for l in open(det_path, encoding="utf-8")]).drop_duplicates("item")
        det = det[det.get("error").isna()] if "error" in det else det
        det["kategorie_code"] = det.categoryIDs.map(lambda x: x[0] if isinstance(x, list) and x else None)
        det["kategorie"] = det.categoryLabels.map(lambda x: x[0] if isinstance(x, list) and x else None)
        det["eu_kofinanzierung_pct"] = pd.to_numeric(det.cofinancingRate, errors="coerce")
        det["empfaenger_typ"] = det.beneficiaries.map(
            lambda b: org_type(b[0]) if isinstance(b, list) and b else "Sonstige / unklar")
        d = d.merge(det[["item", "kategorie_code", "kategorie", "eu_kofinanzierung_pct", "empfaenger_typ"]],
                    on="item", how="left")
        d["kategorie_gruppe"] = [efre_group(p, c) for p, c in zip(d.periode, d.kategorie_code)]
        d["fue_projekt"] = d.kategorie_gruppe.eq("F&E-Projekte")
        d["eu_anteil_eur"] = d.total_budget_eur * d.eu_kofinanzierung_pct / 100
    d.to_csv(OUT / "kohesio_ri_projects.csv", index=False)
    return d


# EU intervention fields: 2021-27 (Reg. 2021/1060, Annex I) and 2014-20 (Reg. 215/2014, Annex I)
def efre_group(periode, code):
    if not isinstance(code, str) or not code.isdigit():
        return "ohne Kategorie"
    c = int(code)
    if periode == "2021–2027":
        if c in (9, 10, 11, 12, 28, 29, 30):   # 028 = R&D/transfer cooperation firms-research (incl. joint projects)
            return "F&E-Projekte"
        if 1 <= c <= 8:
            return "Forschungsinfrastruktur & Ausstattung"
        if 13 <= c <= 20:
            return "Digitalisierung"
        if c in (21, 22, 23):
            return "KMU-Investitionen & Wachstum"
        if c in (24, 27):
            return "Innovationsberatung & -gutscheine"
        if c == 25:
            return "Gründung & Inkubation"
        if c == 26:
            return "Cluster & Netzwerke"
        return "Sonstige"
    if c in (2, 60, 61, 62, 64, 65):      # 062 = technology transfer / university-enterprise cooperation
        return "F&E-Projekte"
    if c in (56, 57, 58, 59):
        return "Forschungsinfrastruktur & Ausstattung"
    if c == 63:
        return "Cluster & Netzwerke"
    if c in (1, 3, 4, 66, 67):
        return "KMU-Investitionen & Wachstum"
    if 78 <= c <= 82:
        return "Digitalisierung"
    return "Sonstige"


if __name__ == "__main__":
    pop = rd_spending(); print("rd done")
    fk = foerderkatalog(); print("foekat", fk.shape)
    co = cordis(); print("cordis DE", co.shape)
    ft = fts(); print("fts", ft.shape)
    ko = kohesio(); print("kohesio", ko.shape)
