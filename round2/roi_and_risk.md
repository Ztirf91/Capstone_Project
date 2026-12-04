# ROI and risk: "Is it worth the money?"

*Glasbox – Round 2, UC1 ZIM application copilot. Revised 03.12.2026 for the new scope: the copilot is first tested in **one branch (Erfurt, about 10 staff, about 10 ZIM single-project applications per year)**. Every input is an assumption from `cost_estimation/cost_analysis.md` and `research/use_cases.md` unless marked **new**. Nothing here is a measured result. The pilot measures it. The model is `round2/roi_model.py`; run it to reproduce every number.*

## 1. The question Chleo asks

Does the copilot pay back its build cost, and how wrong can our assumptions be before it stops paying back?

**Short answer.** In Erfurt alone the copilot covers its running cost in every scenario, but 10 applications per year pay back the build slowly: month 24 in the base case. The first year is therefore a **test that costs about €22.5k**: one Erfurt consultant writes the ZIM applications with the copilot. The return comes from what the test unlocks. In year 2 the app is extended to LIFE for another €15,000. The branch then writes four LIFE applications instead of two, at €20,000 instead of €35,000. In expectation this adds €34,600 margin per year and pays back the extension in its first year, but the gain rests on success fees; the fixed fees alone earn slightly less than today. All of this holds only if the freed hours are used (section 4c). Section 6 puts the decision in its economic context: an established consultancy either uses AI to grow, uses it to shrink, or leaves the field to new entrants.

## 2. Inputs

| Input | Value | Source |
|---|---|---|
| Erfurt: ZIM single-project applications per year | 10 (0.8 per month) | **new**, pilot scope |
| Erfurt: share of applications that use the copilot | 100% | **new**, one consultant writes every ZIM application with the copilot |
| LIFE in Erfurt today | 2 applications per year at €35,000 fixed | **new**, firm information |
| Year 2, LIFE in Erfurt with the copilot | 4 applications per year at €20,000 fixed | **new**, firm assumption |
| LIFE success fee | 5% of €2m funding, 20% success probability: €20,000 expected per application | **new**, firm assumption |
| LIFE: consultant hours per application today | 250 h | `use_cases.md` (large EU application) |
| One-off: extension of the app to LIFE | €15,000 fixed price | **new**, offer |
| Productive hours of one consultant per year | 1,600 h | **new**, estimate |
| Pilot length | 12 months | **new**, at less than one application per month a shorter pilot sees too few cases |
| Consultant hours per application today | 60 h | `use_cases.md`, firm view |
| Internal cost per consultant hour | €75 | `cost_analysis.md` |
| One-off: MVP build | €15,000 fixed price | **new**, offer; the effort estimate was 24 days (`cost_analysis.md` §2) |
| One-off: legal and data-protection review | €3,000 | `cost_analysis.md`: €2–4k |
| Running: n8n hosting (EU) | €100 per month | `cost_analysis.md`: €50–100 |
| Running: LangSmith seat | €40 per month | estimate |
| Running: knowledge-base upkeep during the pilot | 2 h per month, €150 | **new**: one programme, a guideline that rarely changes; a monthly check for new FAQ and notices |
| Running: knowledge-base upkeep with a second programme (LIFE) | 1 day per month, €600 | estimate; follows from risk R5 |
| Running: AI calls | €100 per application | conservative upper bound; measured runs cost a few dollars at most |

**Totals:** one-off **€18,000**. Fixed running cost in the pilot **€290 per month**. Variable cost €100 per application. None of these costs shrink with the branch size, and that is the core of the Erfurt calculation.

## 3. Value per application

| Scenario | Hours saved | Value at €75/h | Basis |
|---|---:|---:|---|
| Stress test | 9 h (15%) | €675 | below every external anchor |
| External anchor | 12 h (20%) | €900 | UK bid consultancy with AI agents: 20–25% of ~160 h (vendor case study) |
| **Base case** | **18 h (30%)** | **€1,350** | planning case in `use_cases.md` |
| Pilot target | 40 h (5 consultant days) | €3,000 | 6 → 1 consultant day; the hypothesis the pilot has to prove |

**Important:** saved hours are **capacity**, not cash. They turn into money only if the branch fills them with billable work. In a branch of 10 people the base case frees 180 hours per year, about one person-month. If that time stays idle, the ROI is zero.

## 4. The ZIM case: Erfurt, 10 applications per year, one consultant

### 4a. Result per year

| Scenario | Value of saved hours per year | Running cost per year | Net per year | One-off cost (€18,000) paid back |
|---|---:|---:|---:|---|
| Stress test (15%) | €6,750 | €4,480 | **+€2,270** | after about 8 years |
| External anchor (20%) | €9,000 | €4,480 | **+€4,520** | month 48 |
| **Base case (30%)** | €13,500 | €4,480 | **+€9,020** | **month 24** |
| Pilot target (5 days) | €30,000 | €4,480 | **+€25,520** | month 9 |


**What must be true in Erfurt alone**

- To cover the running cost: **≥ 6 h saved per application**.
- To pay back the one-off cost within 36 months: **≥ 14 h saved per application**. The base case of 18 h clears this.
- At the base case, 3 applications per year cover the running cost. Erfurt has 10.

### 4b. What the pilot year costs

| | Amount |
|---|---:|
| Build, fixed price | €15,000 |
| Legal and data-protection review | €3,000 |
| Running cost, 12 × €290 (hosting €100, LangSmith €40, knowledge-base upkeep €150) | €3,480 |
| AI calls, 10 applications × €100 | €1,000 |
| **Money spent by the end of the pilot year** | **€22,480** |
| Value of the hours saved in that year, base case (10 × 18 h × €75) | €13,500 |
| **Net cost of the test, base case** | **€8,980** |

This is the amount at risk if the firm stops after the pilot. It buys the one number the whole business case depends on: measured hours per application with and without the copilot.

### 4c. Where the money comes from: freed hours

The copilot saves hours. A salaried consultant costs the same whether an application takes 60 or 42 hours, so the saving is capacity first. The hours become money in four ways:

1. **More sales**: the freed time goes into additional applications. This needs more clients, so a larger market share.
2. **Lower staff cost**: fewer colleagues borrowed from other branches, no freelancers or overtime, a post that is not refilled or not created when the firm grows. Dismissals are the hard form of the same effect.
3. **Better applications**: a higher approval rate brings more success fees without more sales. This is a hope, not a measured effect.
4. **More time for client acquisition**: the consultant uses the freed hours to win new clients.

In Erfurt the amounts are too small for staffing decisions: 0.1 to 0.3 of a position means the consultant is no longer overloaded and needs less help from other branches. If none of the four happens, the return is zero and the copilot is a cost.

## 5. Next stage: Erfurt adds LIFE

Today Erfurt writes **2 LIFE applications per year at €35,000 fixed** plus success fee. The app is extended to LIFE for **€15,000 fixed**. With it the branch offers LIFE for **€20,000** and writes **4 applications per year**.

**The message: the lower price pays only if it brings more applications.**

| Per year | Today: 2 at €35,000 | With the copilot: 2 at €20,000 | With the copilot: 4 at €20,000 |
|---|---:|---:|---:|
| Revenue from fixed fees | €70,000 | €40,000 | €80,000 |
| Consultant hours | 500 h | 350 h | 700 h |
| Margin from fixed fees | €32,500 | €13,550 | €27,100 |
| Expected success fees (20% × 5% × €2m each) | €40,000 | €40,000 | €80,000 |
| **Expected margin** | **€72,500** | **€53,550** | **€107,100** |
| **Against today** | | **−€18,950** | **+€34,600** |


- **Same number of applications, less money.** The lower price costs €9,475 of margin per application. Two applications at €20,000 earn €53,550 instead of €72,500 today.
- **More applications turn it around.** From three applications the expected margin is above today; with the planned four it is €107,100, **€34,600 more per year**.
- **More applications are realistic, for two reasons.** The lower price brings demand: €35,000 has deterred clients. And the consultant has the capacity: today he is so overloaded that he brings in colleagues from other branches and passes part of the fee on to them. With the copilot, 10 ZIM and 4 LIFE applications take 1,120 hours, about as much as 10 ZIM and 2 LIFE today (1,100 hours). The work and the money stay in Erfurt.
- **The gain rests on success fees.** On fixed fees alone, four applications at €20,000 earn €5,400 less than two at €35,000. With four applications at 20% each, there is a 41% chance of no success fee in a year.

**Does the €15,000 extension pay back?** A second programme raises the knowledge-base upkeep from 2 h to 1 day per month (+€5,400 per year).

| | First year | Each following year |
|---|---:|---:|
| Change in expected margin (4 instead of 2) | +€34,600 | +€34,600 |
| Extension, one-off | −€15,000 | |
| Extra running cost | −€5,400 | −€5,400 |
| **Net, expected** | **+€14,200** | **+€29,200** |
| Net if no application wins | −€25,800 | −€10,800 |

The 30% time saving on LIFE is untested: the copilot is built for ZIM, and a LIFE application is longer and in English.

**ZIM and LIFE together (base case, change against today)**

| Year | Scope | Fixed fees only | Expected (with success fees) |
|---|---|---:|---:|
| 1 (2027) | ZIM: build, legal review, 10 applications | −€8,980 | −€8,980 |
| 2 (2028) | ZIM + LIFE: extension, 4 LIFE applications instead of 2 | −€16,780 | +€23,220 |
| **Cumulative after year 2** | | **−€25,760** | **+€14,240** |

In expectation both investments together (€33,000 with the legal review) are paid back during year 2. The ZIM figures value saved hours at internal cost; the LIFE figures are changes in margin on sales.

## 6. The economics: three paths for an incumbent

Writing funding applications is a strong AI use case: long structured documents, fixed rules, much repeated research. The technology lowers the cost per application for everyone who uses it. An established consultancy (an incumbent) has three paths.

| Path | What the firm does | What follows |
|---|---|---|
| **1. Adapt and grow** | Implements AI, passes part of the saving on as a lower price, and wins market share | More applications with the same people. This is the bold move, and the LIFE stage in section 5 is this path: €20,000 instead of €35,000, four applications instead of two |
| **2. Adapt and shrink** | Implements AI, keeps prices and volume as they are | The same work needs fewer hours. If the firm does nothing to win more business, the saving only becomes money by cutting the people who write applications |
| **3. Leave it to others** | Does not implement AI | New entrants come into the market with AI copilots and offer the service at lower prices. The incumbent loses market share to them |

**Why path 1 fits an incumbent.** Incumbents hold what new entrants lack: years of applications, funding decisions and reviewer feedback, and consultants who know why applications succeed. That is the material for building very good agents. A new entrant starts with the technology and without this knowledge.

**What the numbers in this document say about the paths.**

- The ZIM stage on its own is path 2 in small: it frees 180 hours per year, about a tenth of a position. Nobody is dismissed for that, and the value appears only if the consultant uses the time (section 4c).
- The LIFE stage is path 1: the margin per application falls, and the gain comes only from the additional applications (section 5).
- Path 3 costs nothing today. Its cost is the market share that goes to new entrants later, and this document does not put a number on it.

## 7. Sensitivity: what moves the result

| Change | Effect |
|---|---|
| **Hours saved** | The main lever in Erfurt. Each extra hour saved per application is worth €750 per year. Below 6 h the branch does not cover its running cost |
| **Knowledge-base upkeep** | The largest running cost. If upkeep takes 1 day instead of 2 h per month, the base case falls from +€9,020 to +€3,620 per year and two of four scenarios turn negative. The pilot logs the real upkeep time |
| **Number of applications** | Fixed costs spread over more cases. 15 instead of 10 applications per year lifts the base case from +€9,020 to +€15,270 per year |
| **LIFE time saving** | Untested: the copilot is built for ZIM, and a LIFE application is longer and in English. At 15% instead of 30% saved the fixed-fee margin falls from €6,775 to €3,962 per application |
| **LIFE price and volume** | The largest lever in year 2. Every client who would have paid €35,000 costs €15,000 of revenue. At €25,000 for four applications the fixed fees alone add €14,600 per year against today |
| **Only 3 LIFE applications instead of 4** | Expected change against today falls from +€34,600 to +€7,825 per year; after the extra running cost only €2,425 per year remain, and the extension takes about six years to pay back |
| **No LIFE win in year 2** (41% likely) | Cumulative result after year 2 is −€25,760 instead of +€14,240; the payback then depends on a LIFE win in a later year |
| **Stronger writing model** (5–10× the token price) | No effect: still far below the €100 per application in the model |
| **Freed hours stay idle** | The return falls to zero and the running cost remains (section 4c) |
| **Not in the model** | Higher approval rates and better use of the eligible costs raise the fee per application. The pilot records both, but 10 cases and funding decisions that arrive months later will not prove an effect within the year |

**Reading:** the ZIM stage alone is a test that pays back slowly (month 24 in the base case). The LIFE stage is where the copilot earns money, and it does so only through more applications and their success fees.

## 8. Client view (pricing, not ROI)

For a client who pays per consultant day, the one-pager example still applies: 6 days × €1,250 = €7,500 → 1 day + €100 AI costs = €1,350, so €6,150 (82%) less per application. This is the **pilot target**, based on one client's recollection of an engagement. It shows the price room, not the firm's profit.

## 9. Risks: the eight that matter most

Scale: likelihood (L) and impact (I) 1–3; score = L × I. The first three are about the product, the next three about the pilot, the last two about the market.

| # | Area | Risk | L | I | Score | Mitigation in the MVP or the pilot | Owner |
|---|---|---|---|---|---|---|---|
| R1 | Regulatory | **Invented facts** in an application. False statements can be subsidy fraud (§ 264 StGB) | 2 | 3 | 6 | Every sentence has an origin (client quote, checked source, derivation); code checks quotes word for word and blocks numbers without evidence; status stays "not ready" until Gate D. Measured: 0 numbers without evidence in all measured runs | Consultant + tech lead |
| R2 | Regulatory | **Confidential R&D data** goes to a US model provider | 2 | 3 | 6 | OpenAI EU project (`eu.api.openai.com`, zero retention), DPA, no training on inputs; only synthetic data until the DPA is signed; AI clause in the client contract | DPO |
| R7 | Operational | **Automation bias**: consultants stop checking drafts | 2 | 3 | 6 | Gate D sign-off is mandatory; random second review in the pilot; Art. 4 AI-literacy training | Team lead |
| R9 | Business | **Overestimated savings**. In Erfurt alone the one-off cost is paid back within three years only above 14 h saved per application | 3 | 3 | 9 | Plan with 20–30%, not 83%; time logs on every pilot application; the rollout decision uses measured hours only | Project lead |
| R11 | Business | **Too few cases to decide**: 10 applications in a year, and funding decisions arrive months after submission. One unusual case shifts the average | 3 | 3 | 9 | Fix the decision rule before the pilot starts (hours per application, consultant rating, share of blocked sentences); also re-run 5–10 past Erfurt applications through the copilot as a comparison; treat approval rates as a long-term metric | Project lead |
| R16 | Business | **Freed hours are not used**: the consultant saves time, but no additional work is sold and no cost falls. The return is zero | 3 | 3 | 9 | Decide before each stage where the hours go (more applications, less help from other branches, acquisition); track billable hours per consultant, not only hours per application | Branch lead Erfurt, CEO |
| R15 | Business | **The lower LIFE price costs margin**: €15,000 less per application on business the branch already wins at €35,000; on fixed fees alone four applications at €20,000 earn less than two at €35,000. The time saving on LIFE is also untested | 3 | 3 | 9 | Set the price after replaying one past LIFE application; test €25,000 first; lower the price only if it demonstrably wins more clients (target: at least 5–6 per year); decide on LIFE after the ZIM mid-point check | CEO |
| R10 | Business | **Competitors** with consultancy-backed AI platforms (e.g. Grantific by Catalyze Group, launched 31.03.2026) | 3 | 3 | 9 | Differentiate on German programmes, consultant-led service and a measured blind comparison | CEO |

**Further risks, each with a mitigation in place:**

- **R5 Outdated rules** (score 6): the rules live in versioned files with source and date; the monthly upkeep is in the running cost.
- **R8 Expert rejection** (6): the consultant co-designs the pilot; the copilot does the tedious parts and shows its sources.
- **R12 Fixed costs do not shrink with the branch** (6): upkeep limited to 2 h per month in the pilot; stop-or-continue decision after 12 months.
- **R13 Dependence on one person** (6): a trained deputy reviews every second application.
- **R14 LIFE revenue depends on success fees** (6): budget with fixed fees only; both figures shown in every calculation.
- **R3 Homogenised applications**, **R4 weaker drafts for less documented clients**, **R6 provider outage** (4 each): see `research/opportunities_risks.md` §5.

**What the risks drive:** R1, R2 and R7 shape the design (evidence checks in code, EU processing, mandatory human sign-off). R9, R11 and R16 shape the pilot (a full year, a decision rule fixed in advance, a plan for the freed hours). R15 and R10 shape the price and market decision in section 6.
