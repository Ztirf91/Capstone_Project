# Data analysis: the R&D funding landscape (Germany and Thuringia)

*Glasbox, Round 1. This analysis supports [sector_research.md](sector_research.md) with project-level public data (§2.1–2.7, market) and with evidence on AI in proposal writing (§2.8, copilot business case). It is the data basis for both dashboard pages.*

**Reproduce:** run `python analysis/01_prepare_data.py`, then `python analysis/02_analysis_charts.py`, then `python analysis/03_build_funding_flows.py`.
- Charts: [analysis/figures/](../analysis/figures/)
- Every number in this document: [analysis/key_figures.json](../analysis/key_figures.json)
- Combined dataset: `data/processed/funding_flows.csv` · Tableau dashboard: [dashboard/](../dashboard/dashboard_documentation.md)

All data is public. No real client data is used. Recipient names never leave the raw folder: the processed files keep only a hashed id and an organisation type.

---

## 1. Data used

| # | Source | What we took | Size | Access / licence |
|---|---|---|---|---|
| A | **BuFI data portal (BMFTR), Tab. 1.1.3** | R&D spending by Land, 1995–2024 | 16 Länder × 28 years | Public HTML table; data from Destatis/Stifterverband |
| B | **Eurostat `rd_e_gerdreg`, `demo_r_d2jan`** | R&D by performing sector for DE and Thuringia (NUTS DEG); population | – | Open API, free reuse with attribution |
| C | **Förderkatalog des Bundes** | All federal project grants with **start date 2019–2026** (CSV export 27.11.2026) | 113,849 rows → **109,223 R&D projects** | Public search, CSV export; **no licence stated** |
| D | **CORDIS Horizon Europe** (bulk CSV, 11/2026) | All projects; participants with seat in Germany, including EIC | 16,795 German participations in 8,393 projects | CC BY 4.0 |
| E | **EU Financial Transparency System (FTS)**, 2021–2025 | Commitments for **LIFE** and **Innovation Fund**, by beneficiary | 12,209 lines EU-wide | Public download, free reuse |
| F | **Kohesio API** (EU Commission) | All ERDF/ESF operations in **all 16 Länder**; filtered to R&D/innovation (PO1 2021–27, TO1 2014–20) | 460,783 operations → **26,008 R&I** (Thuringia: 3,242) | Public API, EU open-data policy |
| G | **ZIM by Land**: BT-Drs. 20/13977 (federal government answer, 26.11.2024) | Approved ZIM funding per Land, 2021–2024 | 16 × 4 values | Official parliamentary document |
| H | **Forschungszulage by Land**: BT-Drs. 21/7999, Tab. 15 (FZulG evaluation, 10.09.2026) | Assessed research allowance and number of tax assessments per Land, 2020–2024 (status 7.10.2025) | 16 values + "not assignable" | Official parliamentary document |
| I | **RIS-Monitoring „FuE-Aktivitäten 2023–2025“** (LEG Thüringen for the Thuringian economics ministry; data from the Thüringer Aufbaubank, status 04/2026) | **FTI-Thüringen** grants by guideline and organisation type, projects starting 2023–25 | 497 projects, €173m | Official public factsheet (PDF) |
| – | deutschlandGeoJSON (GADM-based) | Land outlines for maps | – | Only for drawing maps |

**Kaggle and Hugging Face were checked.**
- **Kaggle:** only an older Horizon 2020 copy of CORDIS. That is outdated compared with source D.
- **Hugging Face:** one dataset, `RCaz/eu-funding-proposals-sft`, with proposal texts for training models. Its origin and licence are unclear, and it has no funding amounts.
- Neither adds anything to the official sources, so neither is used.

**Tried and not used:**
- The LIFE project database: its export runs only inside the browser. FTS (source E) replaces it.
- The Thuringia EFRE list of operations: efre-thueringen.de blocks automated access. Kohesio (source F) replaces it.
- The Thüringer Aufbaubank annual report and management report (aufbaubank.de): the site blocks automated download. They can be downloaded manually in a browser and contain TAB funding volumes by business area.
- The EU State Aid Transparency register (TAM): it lists individual FTI-Thüringen awards above €100k, with the TAB as granting authority. It has no machine-readable bulk export, so the register can only be searched manually.
- The EIC Data Hub: no export. CORDIS (source D) contains the EIC grants.

---

## 2. Key findings

### 2.1 R&D spending: the context
| Indicator | Germany | Thuringia |
|---|---|---|
| R&D spending 2024 | **€137.1bn** | **€2.0bn** (1.5% of DE, rank 10 of 16) |
| R&D per inhabitant | €1,640 | **€955** |
| Growth 2015→2024 (index 2015 = 100) | 154 | **169** |
| Business share of R&D (2023) | **68%** | **43%** (€863m) |

![](../analysis/figures/01_rd_by_land.png)
![](../analysis/figures/03_rd_sector_share.png)

**What this means:**
- Thuringia's R&D is growing faster than the German average.
- But business carries only 43% of it, compared with about two-thirds nationally. Universities and public research institutes carry the rest.
- A likely reason is that the economy is mostly SMEs, with few corporate headquarters (our interpretation).
- For the client, these SMEs are exactly the target group. They do R&D, but they rarely have a funding department of their own.

### 2.2 Federal project funding (Förderkatalog)
- **109,223 R&D projects with €54.3bn** in federal funding, starting 2019–2026. The median grant is **€188k**.
- **By year:** the peak was **€10.1bn in 2022**, followed by a decline:

  | Start year | 2021 | 2022 | 2023 | 2024 |
  |---|---|---|---|---|
  | Funding | €8.3bn | €10.1bn | €7.7bn | €6.5bn |

  2025 and 2026 are not complete yet, because of the reporting delay.
- **Per inhabitant:** Germany €650; **Thuringia €642, rank 6**. Thuringia gets about as much federal R&D money per inhabitant as the average, even though it spends much less on R&D itself.
- **Who receives it:**
  - **Companies get 31% of the volume** (Thuringia: 27%).
  - Universities and research institutes get the majority.
  - **46%** of the projects are **joint projects** (*Verbundprojekte*: several partners, one sub-project each).
- **Repeat business:**
  - 15,459 companies received funding.
  - **36% of them have ≥ 2 projects.**
  - These repeat companies account for **69% of all company projects**.
  - This is a direct argument for client campaigns (UC3): existing clients come back.
- **Follow-on leads:** **3,084 companies** have a federal R&D project ending in the next 12 months (4,092 projects). **103 of these companies are in Thuringia.**
- **Who administers the money:** PT Jülich €21.0bn, DLR-PT €10.2bn, VDI/VDE-IT €9.0bn. These three handle about 75% of the volume.

![](../analysis/figures/05_map_bund_per_capita.png)
![](../analysis/figures/08_repeat_firms.png)
![](../analysis/figures/09_leads_ending.png)

### 2.3 Programmes with project data
| Programme | Source | Period | Projects | Volume | Median grant |
|---|---|---|---|---|---|
| Horizon Europe (German participations) | CORDIS | 2021–26 | 8,393 | €10.26bn | €626k |
| Energy research (BMWE) | Förderkatalog | start 2019–26 | 9,530 | €5.13bn | €303k |
| Energy research (BMFTR) | Förderkatalog | start 2019–26 | 1,869 | €2.54bn | €551k |
| Innovation Fund (German beneficiaries) | FTS | commitments 2021–25 | 39 lines | €1.37bn | €8.9m |
| KMU-innovativ | Förderkatalog | start 2019–26 | 2,877 | €0.80bn | €250k |
| EFRE Thuringia R&D/innovation (PO1) | Kohesio | 2021–27 so far | 1,982 | €0.56bn | €30k |
| IGF (industrial collective research, *Gemeinschaftsforschung*) | Förderkatalog | start 2019–26 | 1,112 | €0.47bn | €480k |
| EIC Pathfinder/Transition (DE) | CORDIS | 2021–26 | 388 | €0.34bn | €691k |
| EIC Accelerator (DE) | CORDIS | 2021–26 | 126 | €0.29bn | €2.5m |
| LIFE (German beneficiaries) | FTS | commitments 2021–25 | 552 lines | €0.27bn | €182k |

**ZIM and Forschungszulage have Land-level data only** (sources G and H, see §2.6).
- **ZIM is not in the Förderkatalog.** Only 97 hits contain "ZIM", and all of them are other programmes.

**No usable data at all:** DBU, UIP, Eurostars and FTI-Thüringen as a separate programme. FTI-Thüringen is partly covered through EFRE/Kohesio. For these, we use the aggregated figures in [sector_research.md §4](sector_research.md).

![](../analysis/figures/11_programme_volume.png)
![](../analysis/figures/12_programme_median.png)

**What this means:**
- The median grants span **three orders of magnitude**, from €30k (EFRE) to €8.9m (Innovation Fund).
- That shapes the business model:
  - **Large EU grants** (EIC, Innovation Fund) carry high success fees, but each application takes a lot of work.
  - **National programmes** (€250–550k) are volume business. This is where AI can save time.

### 2.4 EU level
**Horizon Europe:**
- Germany: €10.3bn so far, i.e. **€123 per inhabitant**.
- Thuringia: **€103m, €49 per inhabitant, rank 13 of 16**.
- Thuringia gets close to the average from federal funding but well below it from the EU. **Untapped EU potential is the clearest market gap.**
- EIC Accelerator: 126 German companies, **2 of them in Thuringia**.
- 43% of the company participations are SMEs.

**Innovation Fund:** Germany is **rank 1** (€1.37bn, 2021–25 commitments).

**LIFE:** Germany is rank 5 (€266m). Belgium leads because many NGOs and associations are based in Brussels.

![](../analysis/figures/13_horizon_per_capita.png)
![](../analysis/figures/14_life_innovationfund_country.png)

### 2.5 Thuringia close-up
- **Jena takes 54%** of all federal and Horizon project funding in Thuringia (€778m). It is followed by Ilmenau (€164m), Erfurt (€121m) and Weimar (€106m).
- **EFRE R&D/innovation:** 3,242 operations with €1.18bn total budget across 2014–20 and 2021–27.
  - They are spread across the whole state, so the coverage is much wider than for federal funding.
  - Many grants are small (median €61k).

![](../analysis/figures/15_th_cities.png)
![](../analysis/figures/16_th_map_kohesio.png)

### 2.6 Combined view: how much goes to Thuringia? (EU, federal, state)

Thuringia's share of the German volume, by programme:

| Benchmark | Thuringia |
|---|---|
| Share of population | 2.5% |
| Share of R&D spending | 1.5% |

| Programme | Level | Period | Germany | Thuringia | TH share |
|---|---|---|---|---|---|
| **ZIM** | Federal | 2021–24 | €1,906m | €94m | **4.9%** |
| KMU-innovativ | Federal | start 2019–26 | €802m | €31m | 3.9% |
| LIFE | EU | 2021–25 | €266m | €9m | 3.4% |
| EIC Pathfinder/Transition | EU | 2022–26 | €340m | €6m | 1.8% |
| EIC Accelerator | EU | 2021–26 | €287m | €5m | 1.7% |
| Energy research (BMFTR / BMWE) | Federal | start 2019–26 | €2.5bn / €5.1bn | €38m / €65m | 1.5% / 1.3% |
| **Forschungszulage** | Federal (tax) | 2020–24 | €1,651m | €15m (320 firms) | **1.0%** |
| **Horizon Europe (without EIC)** | EU | 2021–26 | €9.6bn | €92m | **1.0%** |
| IGF | Federal | start 2024–26 | €472m | €3m | 0.6% |
| Innovation Fund | EU | 2021–25 | €1.37bn | €0 | 0% |
| **EFRE R&D and transfer projects** (EU categories 009–012, 028–030) | State (EU money via the Land) | 2021–27 so far | €3.05bn | €216m | **7.1%** |
| EFRE R&D and transfer projects (categories 002, 060–062, 064–065) | State (EU money via the Land) | 2014–20 | €3.73bn | €265m | 7.1% |
| *EFRE other innovation support* (research infrastructure, SME investment, digital, clusters, start-up funds, vouchers) | *State (EU money via the Land)* | *2021–27 so far* | *€3.60bn* | *€344m* | *9.6%* |

![](../analysis/figures/17_th_share_by_programme.png)
![](../analysis/figures/18_efre_ri_per_capita.png)

**What this means:**
- **EFRE is EU money administered by the Land.** Across all of policy objective 1, Thuringia gets 8.4%, because East German regions receive higher EU allocations. **Most of that is not R&D projects**: it is research infrastructure, SME investment, transfer, start-ups and vouchers (11.3% share). **For R&D projects including transfer cooperations between firms and research (category 028/062, which in Thuringia also contains joint R&D projects), Thuringia's EFRE share is 7.1%** (both periods). Without the transfer category it would be 3.8% (2021–27). Research infrastructure, SME investment (mainly the loan fund "Thüringen-Dynamik – innovativ"), clusters, start-up equity funds and vouchers are excluded. The split uses the EU intervention category of each operation (Kohesio detail data, 26,008 operations).
- **Thuringia is strong where programmes are built for SMEs and grants are paid directly:** ZIM (twice its population share) and KMU-innovativ.
- **It is weak where firms must claim the money themselves or compete Europe-wide:** the Forschungszulage, Horizon Europe and the Innovation Fund, each with about 1% or less.
- **The ZIM application stop (since 07.07.2026) removes Thuringia's most important federal SME programme.** Firms have to move to the Forschungszulage and to EU programmes, which are exactly the instruments they use least so far.
- **This is the core of the business case for Chleo:** that move needs advice, and it needs tools.

### 2.7 Thuringia's own programme FTI-Thüringen, and a cross-check of our data

**FTI-Thüringen, projects starting 2023–25** (source I):

| Guideline | Projects | Grants |
|---|---|---|
| TECHNOLOGIE (R&D projects, incl. joint projects) | 397 | €135.9m |
| PERSONEN (research groups) | 69 | €34.4m |
| TRANSFER ("get started 2gether") | 30 | €2.6m |
| FORSCHUNG (RIS-relevant) | 1 | €0.1m |
| **Total** | **497** | **€173.0m** |

- **By organisation type:** companies 289 projects / €95.3m (212 firms), universities 89 / €35.2m, research institutes 119 / €42.5m.
- **Companies get 55% of FTI-Thüringen.** In the federal Förderkatalog, Thuringian companies get only 27%. The state programme is the most company-oriented funding source in Thuringia.

**Cross-check against the official Thuringian monitoring.** The monitoring evaluates the same sources we use, for 2023–25:

| Figure (Thuringia, start 2023–25) | Official RIS monitoring | Our data | Difference |
|---|---|---|---|
| Federal R&D projects of companies | 341 projects / €163m | 371 / €166m | +9% / +2% |
| KMU-innovativ | 63 / €16.3m | 62 / €16.0m | −2% |
| Horizon Europe projects with Thuringian partners | 145 / €73.3m | 132 / €70.9m | −9% / −3% |
| All federal R&D projects | 810 / €409m | 1,053 / €485m | +30% / +19% |

**What explains the differences:**
- The monitoring keeps only projects in Thuringia's specialisation fields and excludes "other/public" recipients. Our filter is broader.
- In CORDIS, Thuringian Fraunhofer institutes are registered under the Fraunhofer-Gesellschaft in Munich, so they are missing from the Thuringia figures (noted in the monitoring itself).
- **Conclusion:** our pipeline reproduces the official figures within a few per cent for companies and for programmes.

### 2.8 Evidence for the copilot: what AI achieves in proposal writing

The market data above shows *where* the demand is. Whether the **application copilot (UC1)** pays off depends on two questions:
- How much faster is AI?
- How good are its proposals?

**External evidence: Blege (2026)**, SSRN preprint ([doi:10.2139/ssrn.7264680](https://doi.org/10.2139/ssrn.7264680)):
- A system of six specialised agents. They read organisation profiles and funding requirements, draft, review and revise.
- **170 drafts for 120 funding calls**, 6 organisation profiles (including companies).
- **Average runtime 47 min per draft.**
- **Estimated time saving of 95–97.5%** against *estimated* manual preparation times.
- **Blind comparison:** 3 experienced grant writers rated 45 texts (15 human, 15 single agent, 15 multi-agent).

| Criterion (average points) | Multi-agent AI | Human | Gap |
|---|---:|---:|---:|
| Overall quality | 78.2 (SD 11.3) | 87.4 (SD 8.7) | −9.2 |
| Compliance with funding requirements | 84.6 | 89.2 | −4.6 |
| Factual accuracy | 82.1 | 83.8 | −1.7 |

*The overall scores and SDs come from the SSRN abstract. The sub-scores and the volume and time figures come from the full text and were not re-checked by us against the PDF.*

**Reading:**
- AI speeds up the **first draft** dramatically.
- Experts are still clearly better on **overall quality**.
- The gap is smallest on factual accuracy and largest on overall quality, i.e. on the argument, the story and the fit to the evaluators.
- So the expert's time belongs in the argument, not in assembling text. That is the design of UC1.

**Limits:**
1. The saving is measured against *estimated*, not measured, manual times.
2. 47 min is system runtime, not the total effort to a submission-ready proposal.
3. No funding decisions were available yet.
4. No equivalent results for ZIM or LIFE SAP.
5. A preprint, not peer-reviewed.

**Calculation example ZIM (assumptions, not results):**
- Conventional process: 6 consultant days × €1,250 = **€7,500** per application.
- Copilot target: 1 day + €100 AI = **€1,350**.
- That is **5 days freed, €6,150 or 82% less** per application.
- Caveats:
  - The 6 days come from the client's recollection of an engagement.
  - The daily rate and the AI costs are illustrative.
  - **The 1 day is the pilot target.**

**Our own measurements (POC):**
- **PoC v1 (gap check, archived):** on 10 synthetic ZIM profiles it found **32/32 planted gaps**, with **0/108 false alarms** and **0 invented numbers**.
- **Current PoC (application copilot, `n8n/workflow_documentation.md` §5):** a fictional case went from meeting notes to a first draft of the application package a–e with 10/10 text sections and 28 evidence items, 0 code findings and a costing calculated by code. The acceptance test "nothing invented" passed. The run cost about $0.12.
- This measures **one step** of the workflow (gap detection), not the total human effort and not proposal quality.
- Both are the subject of the pilot (see `use_cases.md`, UC1 evaluation).

Data for the dashboard: [dashboard/copilot_case/copilot_case_data.csv](../dashboard/copilot_case/copilot_case_data.csv).

---

## 3. Combined dataset for Tableau: `data/processed/funding_flows.csv`

**One row = programme × Land × year (or period).** 1,629 rows, built by `analysis/03_build_funding_flows.py`.

| Column | Meaning |
|---|---|
| `ebene` | **EU** / **Bund** (federal) / **Land** (state) |
| `programm`, `programm_gruppe` | e.g. "ZIM" in "Bund – direkte Projektförderung"; "Horizon Europe (ohne EIC)" in "EU – direkte Förderung (Brüssel)" |
| `land`, `land_iso`, `ist_thueringen` | Recipient Land (ISO code, e.g. DE-TH, for Tableau maps); "nicht zuordenbar" where the source gives no Land |
| `jahr`, `zeitraum` | Year (project start / commitment / approval year). Empty for the Forschungszulage: there `zeitraum` = "2020–2024" |
| `messgroesse` | **What the amount measures.** Differs by source, see limitation 5 |
| `betrag_eur` | Amount in € |
| `anzahl`, `anzahl_einheit` | Count and its unit (projects, participations, tax assessments, operations) |
| `quelle`, `datenebene` | Source; "Projekt (aggregiert)" vs "Land-Tabelle" |

**Supporting tables:**
- `dim_laender.csv`: population, R&D spending 2024, East/West. Join on `land`.
- `agg_flows_th_share.csv`: the table in §2.6.

**Tableau tips:**
- Put `messgroesse` or `programm` on the filter shelf. Compare **shares and € per inhabitant**, not raw sums across programmes.
- Map: geographic role "State/Province" on `land`, country Germany.
- Thuringia highlight: colour by `ist_thueringen`.
- **"Land" = EU regional funds (EFRE/ESF) that the Länder administer.** It covers all 16 Länder. Purely state-funded programmes are not included (limitation 2).

---

## 4. Dashboard

Two pages:
- **Page 1 (Tableau): market in Thuringia**, with charts B, C, D: share per programme, district map, R&D by sector.
- **Page 2: copilot business case**, from §2.8: study KPIs, blind-comparison dumbbell chart and the ZIM calculation example.

Page 1 shows the market, but not the copilot's value, which is why page 2 was added. Layout, data inputs and caveats: [dashboard/dashboard_documentation.md](../dashboard/dashboard_documentation.md). Live: [Tableau Public](https://public.tableau.com/app/profile/fische.two/viz/FuEFundingThuringia/FuEFundingThuringia).

Intermediate tables (e.g. the cleaned Förderkatalog with 109,223 projects) are re-created in `data/interim/` by `analysis/01_prepare_data.py` and are not part of the repository.

---

## 5. Limitations

**Coverage**
1. **ZIM and the Forschungszulage exist only as Land totals**, with no project, firm or topic level. There are further limits:
   - **ZIM:** the table covers only 2021–2024. Its 2021 total (€701m) is lower than the €756m reported in hib 426/2026, probably because of different counting (e.g. networks).
   - **Forschungszulage:** the figures are *assessed* amounts up to 7.10.2025. Because firms usually claim 1–2 years after the financial year, recent years are heavily under-counted. The €1.65bn for 2020–24 is far below the expected ~€4bn per year. €128m cannot be assigned to a Land.
2. **State programmes are covered only partly:**
   - For **Thuringia**, FTI-Thüringen is included as programme totals for 2023–25 (source I): 497 projects, €173m. These are totals only, with no year or project detail.
   - **FTI-Thüringen is largely EFRE-co-financed, so it overlaps with the Kohesio rows.** Never add the two.
   - For the **other 15 Länder**, only EU-co-financed operations are included (Kohesio). Purely state-funded programmes such as Bavaria's BayTP+ are missing.
3. **The Förderkatalog covers only federal direct project funding**: six ministries, and no institutional funding (e.g. Fraunhofer base funding).
4. **The Förderkatalog lags.** Projects appear only after approval plus at least 60 days, so 2025 and 2026 are incomplete.

**Definitions and comparability**

5. **Amounts are not comparable across sources:**
   - Förderkatalog: total grant over the project's life, counted in its start year.
   - CORDIS: EU contribution per participant.
   - FTS: budget commitment per year and beneficiary. An FTS line is not a project.
   - Kohesio: total eligible budget including co-financing; the EU share is mostly missing.
   - **Never add them up.** The programme chart shows them side by side, each with its period.
6. **The R&D filter in the Förderkatalog is our own rule**, based on the funding profile and excluding Bund–Länder agreements ("BF"). Some non-R&D lines may remain: for example, municipal climate-protection grants via PT-ZUG have small amounts and appear as "Öffentlich".
7. **Programme assignment uses rules:**
   - Energy research = the energy codes of the federal R&D classification (*Leistungsplansystematik*, E*).
   - KMU-innovativ = a match in the project title.
   - EIC = the topic code.
   - These are good approximations, not official totals. For example, the official figure for federal energy research (~€1bn per year) also includes institutional components.
8. **Recipient type is a heuristic**, based on legal form and name (GmbH → company, Universität → university). "Sonstige / unklar" covers 10% of projects but only 6% of the volume.
9. **Firms are counted by recipient name.** Spelling variants and group companies distort the repeat-business count somewhat.
10. **Geography uses the executing site**, not the company's headquarters. Large organisations (Fraunhofer, DLR) are counted at their institute locations.
11. **Locations differ by source:**
    - CORDIS gives the participant's registered seat, so a Jena subsidiary of a Munich group counts as Bavaria.
    - LIFE is distorted by Brussels-based NGOs.
12. **Kohesio limits:**
    - The R&D/other split relies on the EU intervention category recorded per operation. About 2% of R&I operations (€1.3bn, mostly 2014–20) have no category and are counted as "other".
    - The 2021–27 data is still being added.
    - PO1 ("smarter Europe") also contains digitalisation and SME-competitiveness measures, not only R&D.
    - 142 operations (€479m) run across several Länder and are counted once, under the first Land.
    - Most coordinates are municipality centres, not exact addresses.

**Legal and ethical**

13. **The Förderkatalog has no explicit licence.** We use it as an official public source with attribution, and only in aggregated form. ⚠️ Before any commercial use, ask foekat@dlr.de.
14. **Recipients can be natural persons** (sole proprietors, LIFE experts). For that reason:
    - names are hashed and never shown;
    - FTS lines marked "Private Persons" are removed.

**Interpretation**

15. **These figures describe the funding supply, not the consulting market.** How many of these projects used an external consultant is not public. The step from leads to revenue remains an assumption, to be tested in the interviews (sector_research §10).

---

## 6. Completeness estimate

*These are rough estimates, with the reasoning given. They are **not** official figures.*

| Block | What is covered | Estimated completeness | Reasoning |
|---|---|---|---|
| Federal project funding (Förderkatalog) | 6 ministries, direct project funding, start 2019–26 | **~90% for 2019–2024**, ~60–80% for 2025/26 | Official federal register. Gaps: ZIM, the reporting lag, and our R&D filter |
| ZIM | Land totals 2021–24 | **~93%** | Our 2021 value is €701m; hib 426/2026 reports €756m |
| Forschungszulage | Assessed amounts 2020–24 | **low, roughly 30–50%** of what will eventually be paid out for these years | Firms claim 1–4 years late. €1.65bn assessed in 5 years against ~€4bn per year expected in budget planning |
| Horizon Europe / EIC | All signed grants (CORDIS, 11/2026) | **~98% of grants**; EIC equity (~€1.15bn) is missing | Monthly release; only the equity component is outside CORDIS |
| LIFE / Innovation Fund | EU budget commitments 2021–25 (FTS) | **LIFE ~95%; Innovation Fund ~50–70%** | The Innovation Fund is partly paid from ETS revenues and in instalments, so not all awards appear as commitments |
| EFRE R&D/innovation (Kohesio) | All Länder, 2014–20 and 2021–27 | **2014–20 ~95%; 2021–27 ~60–80%** | The 2021–27 data is still being added |
| State programmes, Thuringia (FTI-Thüringen) | Grant totals 2023–25 by guideline | **~95%** of the R&D guidelines (TECHNOLOGIE, PERSONEN, TRANSFER, FORSCHUNG) | Official monitoring based on TAB data. FTI INVEST and non-R&D guidelines are not included |
| Purely state-funded programmes, other Länder | – | **0%** | No open data source |
| Other programmes: DBU, UIP, Eurostars, KfW loans | – | **0%** | No project data |

**Overall:** for the funding years 2021–2024, the dataset covers an estimated **~75–85%** of the public R&D and innovation funding that goes to German organisations as project grants or tax credits. The biggest gaps:
1. the Forschungszulage, because of assessment delays;
2. purely state-funded programmes;
3. the 2025/26 reporting lag.

Institutional funding (e.g. base funding of Fraunhofer and Max Planck) is deliberately excluded: it is not accessible to a funding consultant.

---

## 7. What follows for the project
- **UC1 application copilot:** AI makes drafts fast, but experts still write better (§2.8). The copilot therefore prepares a source-grounded draft and marks where expert judgement is needed. The pilot measures whether total human effort falls from 6 days to 1 without loss of quality.
- **UC3 client campaigns are justified by data:** 69% of company projects go to repeat recipients, and 3,084 companies have a project ending soon. Campaign screening can use the Förderkatalog end dates as a trigger.
- **Thuringia positioning:** federal funding is average, EU funding is weak (rank 13), and business R&D is low. That makes the case for a consultant that brings SMEs into EU and national programmes.
- **Pricing logic:** project sizes span three orders of magnitude, so the AI support should be sized differently for EIC/Innovation Fund (quality) and for national programmes (throughput).
- **Correction for sector_research §4.4:** CORDIS shows about **€2bn per year** in Horizon Europe funding for Germany (2022–2024 by start year). The earlier estimate there (">€1bn per year") is conservative.
