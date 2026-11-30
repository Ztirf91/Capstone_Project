# Dashboard documentation

*Glasbox – Round 1. Two dashboard pages for Chleo, CEO of a funding consultancy (~100 staff) in Thuringia.*

| Page | Question | Role in the pitch |
|---|---|---|
| **1 · Market: R&D funding in Thuringia** (Tableau) | Where does the funding money come from, where is it missing, where are the clients? | Context: why there is demand |
| **2 · Co-pilot business case** (new) | What does AI actually achieve in proposal writing, and what would it mean per ZIM application? | **Core argument for UC1**, the application copilot |

**Why page 2 was added:**
- Page 1 describes the funding *market*. It does not show the value of the copilot, which is what Chleo has to decide on.
- Page 1 stays as context, shortened below.
- Page 2 links external evidence (Blege 2026) to the ZIM calculation example and to our own POC measurement.

---

# Page 2 · Co-pilot business case: from the first AI draft to professional approval

![Co-pilot business case](copilot_case/copilot_business_case.png)

| | |
|---|---|
| **File** | [copilot_case/copilot_business_case.png](copilot_case/copilot_business_case.png) |
| **Data** | [copilot_case/copilot_case_data.csv](copilot_case/copilot_case_data.csv) (one row per figure, with source and caveat) |
| **Key message** | AI makes the **first draft** dramatically faster, but experts still write better proposals. So the copilot does not replace the consultant. It moves the consultant's day to where it decides the outcome. |

## 2.1 Layout

| Block | Content | Source |
|---|---|---|
| **KPI tiles** | 47 min average AI runtime per draft (170 drafts); 95–97.5% estimated time saving | Blege (2026) |
| **Dumbbell chart** | Blind comparison, average points, AI multi-agent vs. human: overall 78.2 vs. 87.4 · funding requirements 84.6 vs. 89.2 · factual accuracy 82.1 vs. 83.8 | Blege (2026) |
| **Method box** | 6 specialised agents; 170 drafts for 120 calls, 6 organisation profiles; 3 experienced writers, blind, 45 texts (15 human / 15 single agent / 15 multi-agent) | Blege (2026) |
| **Workflow text** | "One consultant day for expert refinement": the copilot marks where professional judgement is needed; the consultant clarifies, sharpens and approves | Glasbox target workflow (`research/use_cases.md`, UC1) |
| **Calculation example ZIM** | 6 days × €1,250 = €7,500 → 1 day + €100 AI = €1,350 → €6,150 less (82%) | Assumptions, see §2.3 |

**Colour logic:** AI = rust red, human/target = teal. Values are labelled directly on the points, so the chart does not rely on colour alone.

## 2.2 Source: Blege (2026)

Blege, A. (2026): *Can AI Close the Grant Funding Gap? A Multi-Agent LLM System for Automated Grant Application Generation with Blind Expert Evaluation, Single-Agent Baseline Comparison, and Design Science Research Framework.* SSRN preprint, written 06.04.2026, posted 15.08.2026. [doi:10.2139/ssrn.7264680](https://doi.org/10.2139/ssrn.7264680)

- **Checked against the SSRN abstract:** title, author, dates, blind evaluation by 3 professional writers on 45 applications, and the composite scores (human **87.4, SD 8.7**; multi-agent **78.2, SD 11.3**).
- **From the full text, not re-checked by us against the PDF:**
  - the sub-scores (requirements, factual accuracy);
  - 170 drafts / 120 calls / 6 profiles;
  - 47 min;
  - 95–97.5%.

**Limits of the study, also shown on the page:**
1. **The time saving is compared with *estimated* manual times**, not measured ones.
2. **47 minutes is system runtime, not the total effort** to a submission-ready proposal: review, clarification and approval are missing.
3. **No funding decisions** were available yet, so there is no link to success rates.
4. **The study does not establish equivalent results for ZIM or LIFE SAP.**
5. A preprint, not peer-reviewed.

## 2.3 Calculation example ZIM: assumptions

| | Conventional | Copilot target |
|---|---:|---:|
| Consultant days per application | 6 | 1 |
| Daily rate | €1,250 | €1,250 |
| Consulting fee | €7,500 | €1,250 |
| AI costs (illustrative) | €0 | €100 |
| **Total** | **€7,500** | **€1,350** |

- **6 days** is the client's recollection of a real engagement: an illustrative baseline, not a market average.
- **€1,250** is an assumed daily rate, not validated.
- **1 day** is the **pilot target**, not a result.
- **€100 AI costs** is an illustrative figure.
  - The PoC measured about **$0.12** per first draft of the application package a–e (`n8n/workflow_documentation.md` §5).
  - A full multi-step draft costs more, but is still far below €100.
- **Perspective:** this is the **client view** (fee per application when the saving is passed on). The internal view in `use_cases.md` (UC1 value) uses €75/h internal cost and a conservative **30%** time saving. Both are hypotheses, and the pilot measures which one holds.

## 2.4 Corrections to the image before Round 1 submission

| Where | Now | Should be |
|---|---|---|
| Method box | "The author did not report standard deviations" | **Remove.** The abstract reports SD 8.7 (human) and 11.3 (multi-agent) for the overall score. |
| KPI tile | "95–97,5 %" | "95–97.5%" (English deck: decimal point) |
| Third tile | "Less fees and AI costs" | e.g. "Saving per application (after AI costs)" |

---

# Page 1 · Market: R&D funding for Thuringian companies (Tableau)

| | |
|---|---|
| **Workbook** | [glasbox_thueringen.twbx](glasbox_thueringen.twbx) · [Tableau Public](https://public.tableau.com/app/profile/fische.two/viz/FuEFundingThuringia/FuEFundingThuringia) |
| **Data status** | 27.11.2026 |

![Dashboard](dashboard_screenshot.png)

**Key message:**
- Thuringian companies do little R&D themselves and depend on state and federal funding.
- EU programmes and the R&D tax credit remain largely unused.
- The ZIM stop removes their most important federal programme (≈ €20m per year).
- That gap is the market for the copilot.

## 1.1 Layout

| Element | Shows | Message |
|---|---|---|
| **B – Bars** | Thuringia's share of the German volume per programme, with a reference line at its population share (2.5%) | High in EFRE R&D/transfer (7.1%), ZIM (5.0%), KMU-innovativ (3.9%). Low in EIC Accelerator (1.7%), Forschungszulage (1.0%), Horizon Europe (1.0%), Innovation Fund (0%) |
| **D – Pies** | R&D spending by sector 2023, Thuringia vs. Germany | Business carries only **43%** of R&D in Thuringia (Germany: 69%) |
| **C – Map** | Federal R&D funding to companies per district, project start 2019–26 | Jena €141m, Erfurt €55m, Ilm-Kreis €36m |

**Key figures alongside** (`tableau_thueringen/th_1_kennzahlen.csv`):
- R&D spending of €955 per inhabitant (Germany: €1,640).
- ZIM stop ≈ €20m per year.
- 445 of 479 funded firms have no EU project.

**Colours:** Land green, Bund blue, EU orange. Sectors in violet and greys. The map uses one blue scale, and the palette was checked for colour-blind safety.

## 1.2 Data and method (short)

- All data is public; recipient names are hashed and never shown.
- **Sources:**
  - Förderkatalog des Bundes;
  - BT-Drs. 20/13977 (ZIM) and 21/7999 (Forschungszulage);
  - CORDIS, EU FTS, Kohesio;
  - Eurostat `rd_e_gerdreg`;
  - RIS monitoring Thuringia.
- **Pipeline:** `analysis/01_prepare_data.py` → `02` → `03_build_funding_flows.py` → `04_thueringen_dashboard.py`.
- Method and all figures: [research/data_analysis.md](../research/data_analysis.md).
- **Cross-check against the official RIS monitoring 2023–25:** federal funding €166m (ours) vs. €163m; KMU-innovativ €16.0m vs. €16.3m.

## 1.3 Main limitations

1. **Programmes are not additive** (grant, EU contribution, tax credit, total budget), so chart B compares shares, not amounts.
2. **ZIM and Forschungszulage exist only as Land totals.** The Forschungszulage figures are heavily under-counted for recent years.
3. **The map shows federal project funding only.** Location = executing site.
4. **"Companies"** is a rule-based classification by legal form.
5. **The figures describe the funding supply, not the consulting market.**

Full list: [research/data_analysis.md §5](../research/data_analysis.md).

**Update:** re-run the scripts in `analysis/`, then in Tableau use *Data → Refresh* and re-publish.
