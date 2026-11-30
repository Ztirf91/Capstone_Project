# Dashboard documentation: R&D funding for Thuringian companies

*Glasbox – Round 1. Tableau dashboard for Chleo, CEO of a funding consultancy (~100 staff) in Thuringia.*

| | |
|---|---|
| **Workbook** | [glasbox_thueringen.twbx](glasbox_thueringen.twbx) (Tableau Public, packaged with data) |
| **Live version** | [public.tableau.com/…/FuEFundingThuringia](https://public.tableau.com/app/profile/fische.two/viz/FuEFundingThuringia/FuEFundingThuringia) |
| **Screenshot** | `TODO: dashboard_screenshot.png` |
| **Data status** | 27.11.2026 |
| **Target picture** | [tableau_thueringen/zielbild_dashboard.png](tableau_thueringen/zielbild_dashboard.png) |

![Dashboard](dashboard_screenshot.png)

---

## 1. Purpose and key message

**Question for Chleo:** where does the R&D and innovation money for Thuringian companies come from, where is it missing, and where are the clients?

**Key message (one sentence):** Thuringian companies do little R&D themselves and rely on state and federal funding. EU programmes and the R&D tax credit (Forschungszulage) remain largely unused, and the stop of ZIM removes their most important federal programme. That gap is the market for an AI-supported funding consultancy.

**How it supports the project:**
- It quantifies the market gap behind the use cases: the EU gap and the ZIM stop for the application copilot (UC1, LIFE SAP and ZIM), and the repeat recipients and expiring projects for client campaigns (UC3).
- It shows where in Thuringia the potential clients sit.

---

## 2. Layout

One page. Title: *"F&E- und Innovationsförderung an Thüringer Unternehmen · EU, Bund, Land · Stand 11/2026"*.

| Position | Element | Shows | Message |
|---|---|---|---|
| top left | **B – Bars** | Thuringia's share of the German volume per programme, with a reference line at its population share (2.5%) | High in EFRE R&D/transfer (7.1%), ZIM (5.0%) and KMU-innovativ (3.9%); low in EIC Accelerator (1.7%), Forschungszulage (1.0%), Horizon Europe (1.0%) and Innovation Fund (0%) |
| top right | **D – Pies** | R&D spending by sector 2023, Thuringia (€1,991m) vs. Germany (€132.0bn); business R&D per inhabitant in the subtitle | Business carries only **43%** of R&D in Thuringia (Germany: **69%**); €411 vs. €1,082 per inhabitant |
| bottom | **C – Map** | Federal R&D funding to companies per district (22 districts), project start 2019–26; tooltip with number of funded firms and firms whose project ends within 24 months | Jena dominates (€141m), followed by Erfurt (€55m) and the Ilm-Kreis (€36m) |

**Key figures used alongside the dashboard** (in the presentation; values in `tableau_thueringen/th_1_kennzahlen.csv`):

| Figure | Value |
|---|---|
| R&D spending Thuringia 2024 | €2.0bn (€955 per inhabitant vs. €1,640 in Germany) |
| Loss through the ZIM stop | ≈ €20m per year |
| Funding to Thuringian companies (state + federal + EU, project start 2023–25) | €283m |
| Funded firms without an EU project | 445 of 479 |

**Colour logic (consistent across the dashboard):**
- **Funding level:** Land green `#00b894`, Bund blue `#257de0`, EU orange `#f47230`.
- **Sectors in D:** business violet `#6a4ce2`, universities and state in greys.
  - D deliberately does not reuse blue, orange or green, so that no colour means two things.
- **Map:** one sequential blue scale.
- The palette was checked for colour-blind safety.

**Interactions:**
- Tooltips on every element show the values, the source and the caveat.
- The map is fixed (no pan or zoom), so the layout stays stable.

---

## 3. Data sources

All data is public. No personal data is used: recipient names are hashed in the processing step and never shown.

| Element | Source | Prepared by |
|---|---|---|
| KPI 1 | BMFTR data portal / BuFI Tab. 1.1.3 (Destatis, Stifterverband); Eurostat population | `analysis/01_prepare_data.py` |
| KPI 2 | Bundestag printed paper 20/13977 (ZIM by Land, 2021–24) | `analysis/03_build_funding_flows.py` |
| KPI 3 | RIS-Monitoring Thüringen 2023–25 (state programme FTI-Thüringen, data from the Thüringer Aufbaubank); Förderkatalog des Bundes; CORDIS | `analysis/04_thueringen_dashboard.py` |
| KPI 4 | Förderkatalog des Bundes; CORDIS Horizon Europe (name matching) | `analysis/04_thueringen_dashboard.py` |
| C | Förderkatalog des Bundes (CSV export 27.11.2026); district boundaries GADM / deutschlandGeoJSON | `analysis/04_thueringen_dashboard.py` → `th_4_kreise.geojson` |
| D | Eurostat `rd_e_gerdreg` (NUTS DEG, 2023) | → `th_5_fue_sektoren.csv` |
| B | Förderkatalog; BT-Drs. 20/13977 (ZIM) and 21/7999 (Forschungszulage); CORDIS; EU Financial Transparency System; Kohesio (EU Commission) | `analysis/03_build_funding_flows.py` → `th_3_anteil_programme.csv` |

**Dashboard input files** (in `tableau_thueringen/`), one Tableau data source each:
- `th_3_anteil_programme.csv`
- `th_4_kreise.geojson`
- `th_5_fue_sektoren.csv`
- KPI values: `th_1_kennzahlen.csv`

**Pipeline:** `01_prepare_data.py` → `02_analysis_charts.py` → `03_build_funding_flows.py` → `04_thueringen_dashboard.py`.
- The full combined dataset (EU, federal and state funding for all 16 Länder) is `data/processed/funding_flows.csv`.
- The method and all figures are documented in [research/data_analysis.md](../research/data_analysis.md).

**Cross-check:** our Thuringia figures match the official RIS monitoring for 2023–25 within a few per cent:

| | Our data | RIS monitoring |
|---|---|---|
| Federal funding to companies | 371 projects / €166m | 341 projects / €163m |
| KMU-innovativ | 62 projects / €16.0m | 63 projects / €16.3m |

---

## 4. Key definitions

- **"Companies"**: recipients with a company legal form (GmbH, AG, KG …). This is a rule-based classification, not an official one.
- **EFRE R&D and transfer projects**: EU regional funds administered by the Land, filtered by EU intervention category.
  - **Included:** 2021–27 codes 009–012 and 028–030; 2014–20 codes 002, 060–062, 064–065.
  - **Excluded:** research infrastructure, SME investment (incl. loan funds), digitalisation, clusters, start-up equity funds, vouchers.
  - Without the transfer category, Thuringia's share would be 3.8% instead of 7.1%.
- **Share per programme**: Thuringia's amount divided by the German amount that can be assigned to a Land, within one programme and period.
- **Leads (24 months)**: companies whose federal project ends between 27.11.2026 and 26.11.2028.

---

## 5. Limitations (also shown as captions in the dashboard)

1. **Programmes are not additive.** Periods and measures differ:
   - approved grant (Förderkatalog)
   - EU contribution (CORDIS)
   - commitment (FTS)
   - assessed tax credit (Forschungszulage)
   - total budget including co-financing (Kohesio)

   Chart B therefore compares shares, not amounts.
2. **ZIM and Forschungszulage exist only as Land totals.**
   - ZIM covers 2021–24 only.
   - The Forschungszulage figures contain only amounts assessed by 10/2025. Firms claim 1–4 years late, so recent years are heavily under-counted.
3. **The map shows federal project funding only.** State and EU funding per district is not available in comparable form. The location is the executing site, not the company headquarters. 2025/26 is incomplete because of the reporting lag.
4. **EFRE is high partly by design.** East German regions receive higher EU allocations. The boundary between "R&D" and "transfer" is fuzzy; the chosen definition is documented above.
5. **KPI 4 relies on name matching** between the Förderkatalog and CORDIS. Spelling variants can shift the number slightly.
6. **Sector data (D) exists regionally only up to 2023.** "State & other" includes private non-profit organisations.
7. **The figures describe the funding supply, not the consulting market.** How many projects used a consultant is not public.

Sources and caveats per chart are in the tooltips and in the files' `quelle` / `hinweis` columns. Overall completeness and further caveats: [research/data_analysis.md §5–6](../research/data_analysis.md).

---

## 6. How to update

1. Re-run the four scripts in `analysis/`. The raw data downloads are described in `research/data_analysis.md §1`.
2. In Tableau: **Data → Refresh**, or re-upload the files in the browser version.
3. Re-publish and download the `.twbx` into this folder.
