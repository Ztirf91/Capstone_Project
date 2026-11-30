# Sector Research — R&D and Innovation Funding Consultancy (Germany, medium-sized)

> Every number has a source or is marked *estimate* / *hypothesis*. Sources were accessed on 26–27.11.2026. Points marked **(background)** are well-established economics or law that is not tied to one web source. Vendor statements are marked *vendor*. Interviews with practitioners are planned and will be added in §10.

## 1. Sector, scope and company size

| | |
|---|---|
| **Sector** | R&D and innovation funding consultancy (*Fördermittelberatung für F&E und Innovation*): helps SMEs and the Mittelstand find, apply for, and manage public **R&D and innovation** funding at state, federal and EU level, including the R&D tax credit |
| **In scope** | R&D grants (ZIM, KMU-innovativ, energy research, Horizon Europe, Eurostars), innovation and first-of-a-kind demonstrators (EIC Accelerator, UIP, DBU, LIFE SAP, Innovation Fund), R&D tax credit (Forschungszulage), state R&D programmes (Thuringia as an example of the state level: FTI-Thüringen, plus InnoInvest as an innovation-investment edge case) |
| **Out of scope** | Pure investment, efficiency and decarbonisation subsidies without R&D content (e.g. BIK, EEW, GRW, GreenInvest Ress, Digitalbonus), loans (Thüringen-Dynamik), start-up and hiring subsidies. These programmes exist and consultancies often sell them as well, but they are not our focus |
| **Company size** | **Medium, ~100 employees**, several offices in Germany |
| **Client (scenario)** | Chleo, CEO. Fictional company, modelled on the public profile of the segment (e.g. EurA AG). No internal company data is used |
| **Why medium fits** | It has some processes, some budget, and maybe one IT person. A small tool on top of email, documents and CRM is realistic. A large IT project is not |

"AI for consultancies" is too vague. **"AI for a 100-person R&D funding consultancy whose bottleneck is senior consultant time"** is specific enough to build for.

## 2. R&D in Germany and why the state funds it

### 2.1 R&D spending in Germany: the target group in numbers

| Fact | Number | Source |
|---|---|---|
| Total R&D spending 2024 (business, universities, state, private non-profit) | **€137.1bn** (+3.8% on 2023), **3.17% of GDP**, a record; the EU 3% target is met | [Bundesbericht Forschung und Innovation 2026, Daten und Fakten](https://www.bundesbericht-forschung-innovation.de/wp-content/uploads/Bundesbericht-Forschung-und-Innovation-2026-Daten-und-Fakten.pdf) (preliminary) |
| **Business** (internal R&D) | **€92.5bn** (~two thirds), **2.14% of GDP**; growth is flattening (+2.3%) | [Stifterverband fue facts 2024](https://www.stifterverband.org/sites/default/files/2026-04/fue-facts_2024.pdf) |
| **Universities** | **0.56% of GDP** ≈ **€24bn** *(estimate: GDP derived from €137.1bn / 3.17%)* | same |
| **State research institutes + private non-profit** | ≈ **€20bn** *(estimate: remainder)* | derived |
| Concentration | automotive alone: **€31.3bn** internal R&D in 2024, so business R&D is dominated by large firms | Stifterverband |
| Contract R&D | **26%** of business R&D spending goes to external R&D contracts (2023, record) | Stifterverband |
| Firms doing R&D continuously | **~45,200** (Mannheim Innovation Panel 2024, as cited in the Forschungszulage evaluation) | ⚠️ [BT-Drs. 21/7999](https://dserver.bundestag.de/btd/21/079/2107999.pdf) |
| Political target | **3.5% of GDP**; the original 2025 deadline was missed and is now pushed back to 2030 | [Forschung & Lehre](https://www.forschung-und-lehre.de/politik/fue-quote-von-35-prozent-auf-2030-verschoben-7737) |

**So what:**
- Funding programmes exist to push **business R&D** up, especially in SMEs, which carry only a small share of the €92.5bn.
- To reach 3.5%, business R&D would need to grow much faster than +2.3% a year. The Forschungszulage extension (2026) and programmes such as ZIM are the main levers.
- Market potential *(estimate, different reference periods)*: ~20,300 firms had applied for the Forschungszulage by 2025, against ~45,200 firms doing continuous R&D. **Fewer than half of the potential users** have applied, and firms that do R&D only occasionally come on top.

### 2.2 Market failures: why the state pays for private R&D

| Reason | What it means | Evidence |
|---|---|---|
| **Knowledge spillovers** (positive externality) | A firm cannot keep all the benefits of its R&D. Competitors, suppliers and customers learn from it. Social returns are higher than private returns, so firms invest **less** in R&D than would be good for the economy | Classic argument: Nelson (1959), Arrow (1962) **(background)**. Empirical surveys usually find social returns well above private returns, e.g. Hall, Mairesse & Mohnen (2010) **(background)** |
| **Financing constraints** | R&D is risky and intangible. Banks cannot use it as collateral, and the firm knows more about its project than the lender does (information asymmetry). SMEs are hit hardest | Hall & Lerner (2010) **(background)**. In Germany, **35%** of SMEs report financing obstacles to innovation ([KfW Fokus 520](https://www.kfw.de/PDF/Download-Center/Konzernthemen/Research/PDF-Dokumente-Fokus-Volkswirtschaft/Fokus-2025/Fokus-Nr.-520-November-2025-Innohemmnisse.pdf)) |
| **Coordination / system failures** | Firms and research institutes do not cooperate on their own, even when cooperation would pay | This is why **collaborative** formats exist: ZIM cooperation projects, Horizon consortia, Eurostars **(background)** |
| **Mission / direction** | The state wants innovation in specific directions: energy transition, climate, sovereignty | 8th Energy Research Programme with 5 missions; Innovation Fund financed by ETS revenues (§4) |

**Does it work?** Mostly yes, but the effect is partial:
- **ZIM:** each € of funding triggers **~90 cents of extra company R&D**, strongest for R&D newcomers ([BMWE ZIM page, evaluation 2024](https://www.bundeswirtschaftsministerium.de/Redaktion/DE/Artikel/Mittelstand/innovationsfinanzierung-zim.html)).
- **Forschungszulage:** firms with a positive certificate report **+13.7%** R&D spending on average. The evaluators recommend targeting SMEs better ([Bundestag hib 710/2026](https://www.bundestag.de/presse/hib/kurzmeldungen-1211970)).

### 2.3 Two types of instrument

| | **Direct project funding** (grants: ZIM, KMU-innovativ, Horizon…) | **Tax credit** (Forschungszulage, in Germany since 2020) |
|---|---|---|
| Logic | The state **selects** projects in a competition and can steer topics | Every firm with eligible R&D gets it, with **no selection** and no topic steering |
| Budget | Capped. When the money is gone, the programme stops (see ZIM stop, §5) | It is a legal entitlement with no budget cap |
| Effort | High: proposal, evaluation, reporting, final accounts | Lower, but still two steps (BSFZ certificate + tax office) |
| For the consultancy | Writing and project management, the core business | High-volume and more standardised, so it is the first to be **automated** (§6.3) |

### 2.4 Who decides and who administers: how funding works

Parliament decides **how much money** there is. Ministries decide **what is funded** in guidelines. Project management agencies (*Projektträger*) **carry it out** for the ministries. The exception is the Forschungszulage, which is a law.

```
Parliament (budget law)        →  money per programme, year by year
   ↓
Ministry (BMWE, BMFTR, BMUKN…)  →  funding guideline / call (Bundesanzeiger): purpose, target group,
   ↓                               eligible costs, rates, procedure, within budget law + EU state-aid law
Projektträger (PtJ, DLR-PT,     →  advises, checks, organises evaluation, prepares or issues the decision,
VDI/VDE-IT …)                      monitors the project, checks the proof of use
   ↓
Applicant (+ consultant)        →  sketch / application → grant decision → project → reports → proof of use
```

| Level | Who | What they decide | Examples and numbers |
|---|---|---|---|
| **Legislator** | Bundestag (federal), state parliaments, EU Council + Parliament | the **budget**: how much money per programme and year (budget law). Usually **not** the content of a grant programme | ZIM: €558.4m (2026), ~€539m planned (2027) ([hib 695/2026](https://www.bundestag.de/1211022)). EU: Horizon Europe is set by an EU **regulation** (law) for 2021–27 |
| **Exception: R&D tax credit** | Bundestag | the Forschungszulage is a **law** (FZulG). Anyone who meets the criteria has a **legal entitlement**: no guideline, no Projektträger, no budget cap | certification by the BSFZ, payment via the tax office (§4.2) |
| **Ministry** | e.g. BMWE (ZIM, energy research), BMFTR (KMU-innovativ, Eurostars), BMUKN (UIP); in Thuringia the state ministry | the **funding guideline** (*Förderrichtlinie*) or **call** (*Bekanntmachung*): purpose, who may apply, what costs count, funding rate, procedure, deadlines. Legal basis: §§ 23, 44 BHO + EU state-aid law (AGVO) | A guideline is an administrative rule, not a law. As a rule it gives **no legal entitlement** to a grant; it binds the administration to treat equal cases equally **(background)** |
| **Projektträger** (project management agency) | appointed by the ministry, e.g. **Projektträger Jülich** (PtJ), **DLR Projektträger**, **VDI/VDE-IT** | implement the guideline: advise applicants, check eligibility, organise the expert evaluation, prepare or (on behalf of the ministry) issue the **grant decision** (*Zuwendungsbescheid*), monitor projects, check the proof of use. They are **bound by the guideline** and cannot change it | **PtJ 2025:** €4.37bn paid out, **27,621** ongoing projects, **6,364** new, 1,663 staff ([PtJ](https://www.ptj.de/veroeffentlichungen/aktuelles/geschaeftszahlen-2025-ausgezahltes-foerdervolumen-bei-fast-4-4-milliarden-euro)). **DLR-PT 2024:** >13,500 projects, €1.89bn ([DLR-PT](https://projekttraeger.dlr.de/media/gb/DLR-PT-Geschaeftsbericht-2025.pdf)). Energy research: PtJ leads a consortium with VDI/VDE-IT, Deloitte and CMS ([PtJ](https://www.ptj.de/projektfoerderung/angewandte-energieforschung/index.php?index=8)) |
| **EU** | European Commission + executive agencies (CINEA, EISMEA/EIC, REA) | **work programmes** with calls and topics. **Independent external experts** score the proposals, the agency signs a **grant agreement** (a contract, not an administrative decision) | National Contact Points (NCPs) advise for free in Germany |
| **State** | state ministry + development bank (Thuringia: **TAB**) | state guideline, often co-financed by EU structural funds (EFRE) | FTI-Thüringen via TAB and the EFRE portal (§4.3) |

**A common misunderstanding:** most programmes are not set by the legislator. Parliament sets the **money**, and the **ministries** design the programmes in guidelines. Only the Forschungszulage (and EU programme regulations) are laws. Projektträger administer a budget under a guideline, applicants compete for it, and the Projektträger must follow the guideline.

**Where the consultancy fits:** Projektträger advice is free and neutral, but it does not write the application or take on the risk. The consultant works on the **applicant's side** and translates the project into the logic of the guideline and the evaluators.

### 2.5 Topic-open vs. thematic programmes

| | **Topic-open** (*themenoffen / technologieoffen*) | **Thematic** (*themengebunden*) |
|---|---|---|
| Logic | any R&D topic qualifies if the formal criteria are met (R&D character, firm size, novelty) | the ministry or the EU sets **technology fields, missions or call topics** |
| Examples | **Forschungszulage** (all R&D, no topic rules), **ZIM** (any technology, SMEs), **EIC Accelerator Open**, **Eurostars**; within one field also DBU and UIP (environment) and FTI-Thüringen | **KMU-innovativ** (technology fields), **8th Energy Research Programme** (5 missions), **Horizon Europe Pillar II** (topics per call), **LIFE SAP** (sub-programmes), **Innovation Fund** (net-zero technologies) |
| Timing | Forschungszulage: **at any time, even retroactively** for projects that have already started or ended, as long as the tax assessment period is open (e.g. financial year 2022 until 31.12.2026, [Grantonomy](https://www.grantonomy.de/forschungszulage-beratung-vergleich), *vendor*). ZIM: open all year (when not stopped), but **before** the project starts | deadlines and cut-off dates; always **before** the project starts |
| Selection | Forschungszulage: no competition (entitlement). ZIM: quality check against criteria | competition against other proposals for one budget |
| For the consultancy | high volume, more standardised, price pressure | fewer, larger and harder applications; the call text must be "decoded" |
| For the AI | first **quick check** for SMEs (UC2); **client screening** when a programme reopens (UC3) | **decoding the call** into a requirements matrix (UC1); **client campaigns** when a call opens (UC3) |

**The key difference:** only the Forschungszulage works **retroactively**. Every grant requires the application **before** the project starts (the incentive effect under EU state-aid law, §2.6). A firm that starts first and only then looks for a grant has lost the grant, but can often still use the Forschungszulage.

### 2.6 Why it is so bureaucratic

The bureaucracy is not an accident. It follows from four rules:

1. **Budget law.** Grants are taxpayers' money. Under the Federal Budget Code (§§ 23, 44 BHO), the state may give grants only for a defined purpose and must check that the money was used for it. That check produces the proof of use (*Verwendungsnachweis*), audit rights and repayment claims **(background)**.
2. **EU state-aid law.** Most national R&D grants are state aid under the General Block Exemption Regulation (AGVO/GBER, Art. 25). It caps aid intensities by type of research (higher for industrial research than for experimental development, bonuses for SMEs and collaboration). It also requires an **incentive effect**: the application must come **before the project starts**. That is the origin of the "no project start before application" rule in almost every programme **(background)**.
3. **Competition between applicants.** If funding is selective, proposals must be **comparable**. That is why there are fixed templates, page limits, scoring criteria and evaluator panels. Horizon success rates of **~12%** mean that many proposals are written and rejected ([Science|Business](https://sciencebusiness.net/news/r-d-funding/horizon-europe/data-corner-horizon-success-rates-are-dropping)).
4. **Fraud and double-funding control.** Cumulation rules, de-minimis declarations, SME status checks and time sheets protect against double funding. Subsidy fraud is a criminal offence (§ 264 StGB, see risk R1 in `opportunities_risks.md`).

On top of this comes **fragmentation**. The EU, the federal government (several ministries since the 2025 reorganisation into BMWE and BMFTR), 16 states and foundations each run their own programmes with their own guidelines, portals (EU Funding & Tenders portal, easy-Online, ZIM portal, BSFZ portal, TAB EFRE portal), forms and deadlines.

**Policymakers know this is a problem:**
- **46%** of SMEs say bureaucracy is their main obstacle to innovation, ahead of financing (35%) and skills (34%) ([KfW Fokus 520](https://www.kfw.de/PDF/Download-Center/Konzernthemen/Research/PDF-Dokumente-Fokus-Volkswirtschaft/Fokus-2025/Fokus-Nr.-520-November-2025-Innohemmnisse.pdf)).
- A KPMG study for the Baden-Württemberg Regulatory Control Council (*Normenkontrollrat*) finds that clearer forms, consistent terms, digitalisation and reachable case officers could cut the cost of grant procedures by **40%** ([business-punk summary](https://www.business-punk.com/business/wer-foerderantraege-stellt-braucht-sehr-viel-geduld/)).
- The federal government is planning an **Innovation Freedom Act** (*Innovationsfreiheitsgesetz*) to reduce research bureaucracy ([BT-Drs. 21/3148](https://dserver.bundestag.de/btd/21/031/2103148.pdf)). Flat rates are spreading: a 20% overhead flat rate in the Forschungszulage since 2026, lump sums in Horizon Europe.

## 3. The funding jungle: why firms outsource

### 3.1 The effort over the whole life cycle

Firms think of "the application", but the application is only the first of three phases:

| Phase | What has to be done | Typical pain |
|---|---|---|
| **Before approval** | Find the right programme among thousands (e.g. **>3,200** listed by FörderBase, **>13,000** by Reflecta; counts depend on the definition, *vendor*); check eligibility and stacking rules; build a consortium; write a sketch and then the full proposal (project description, work plan, cost plan, SME and de-minimis declarations); **must not start the project** | Search costs, unclear rules, writing time (~**160 h** for a typical proposal, [Maybe\* / JMJW](https://www.maybetech.com/case-studies/jmjw), *vendor*), waiting (ZIM ~3 months, EU projects 6–12 months) |
| **During the project** | Funding draw-downs (*Mittelabrufe*), interim reports, time sheets per employee, change requests for any shift in costs or schedule | Ongoing admin, often done by engineers who would rather do R&D |
| **After the project** | Proof of use (*Verwendungsnachweis*: technical report + financial statement), audits, document retention for years | Errors lead to **repayment with interest**, so this is the phase with the highest financial risk |

### 3.2 Why a consulting market exists, even though firms could apply themselves

| Reason | Explanation |
|---|---|
| **Infrequent use** | An SME applies maybe once every few years, so it never builds a routine. A consultant does it every week and has economies of scale and a learning curve |
| **Specialist knowledge** | The consultant knows the guidelines, the evaluators' expectations and the typical reasons for rejection, and knows which programme to use when one is closed (e.g. the ZIM stop, §5) |
| **Opportunity cost** | The scarce people in an SME (CTO, engineers) are the ones who would have to write the proposal |
| **Risk transfer** | A **success fee** means the consultant carries the risk of rejection. The client pays only when the money comes in |
| **Networks** | Partner search for consortia (research institutes, foreign partners for Eurostars/Horizon) |
| **Compliance after approval** | Correct accounting avoids repayments. This is often the strongest argument for a long-term mandate |
| **Low entry barriers** | "Fördermittelberater" is not a protected title, so anyone can enter. Exception: the tax part of the Forschungszulage borders on tax advice, which is reserved for tax advisers (StBerG) **(background, to verify)**. That is why tax firms are in this market too |

Even the state accepts that firms need help. Thuringia **subsidises the consultant**: the FTI-Thüringen voucher **InnoPrepare** pays 50% of external preparation of federal and EU applications, since 2026 up to **€100k per applicant and year** (§4.3). The federal voucher programme go-inno has ended.

### 3.3 Pricing (vendor sources, to validate in interviews)

| Model | Typical range | Source |
|---|---|---|
| Success fee on approved grant (general) | **5–15%** | [FörderBase](https://www.foerderbase.de/foerdermittel) (*vendor*) |
| Success fee, Forschungszulage | **10–25%**, sometimes tiered (e.g. 20% up to €500k, 12% above) | [Grantonomy comparison 2026](https://www.grantonomy.de/forschungszulage-beratung-vergleich) (*vendor*) |
| Fixed fee per application | **€1,000–10,000+** (general); Forschungszulage **€15–100k** depending on volume | FörderBase; Grantonomy (*vendor*) |
| Hybrid | small upfront fee + reduced success fee; first meeting usually free | [Seedwise](https://www.seedwise.de/blog/was-kostet-foerdermittelberatung-honorarmodelle-2026), [selbststaendig.de](https://www.selbststaendig.de/foerdergelder-beantragen-foerdermittelberatung) |
| Consultant salary | median **€49,000** gross/year | [StepStone](https://stepstone.de/gehalt/Foerdermittelberater-in.html) |

### 3.4 The counter-trend: firms do it themselves

Not every firm outsources. From sales experience (*observation, to be validated in interviews*), many firms apply on their own, because the amounts at stake are high. For firms that apply regularly, **hiring an in-house funding manager** often pays off faster than paying success fees.

**Rough break-even:**
- **Cost of an in-house manager:** a median salary of €49k plus about 20% employer costs is roughly **€60k per year**.
- **Equivalent in success fees:**
  - at 10%, the same €60k is paid once the firm wins about **€600k of grants per year**;
  - at the 15–25% common for the Forschungszulage, already at **€240–400k**.
- **Who crosses the threshold:** firms with several projects reach this quickly. The data shows that these firms exist: **36%** of funded companies have two or more federal projects, and they hold **69%** of all company projects (data analysis §2.2).

**These in-house teams compete with consultancies like EurA**, especially for their best clients: the frequent, larger applicants.

**AI is likely to push this further.** General chatbots and the new grant tools (§6.3) make drafting, programme search and checklists easier for in-house staff. Part of the market may therefore shift from "outsource the application" to "do it in-house with AI".

**Consultancies keep their edge where firms apply rarely or the work is hard to build up internally:**
- complex EU programmes and consortia;
- partner networks;
- compliance and audits after approval;
- risk transfer through success fees.

**A possible answer for Chleo:** offer the AI tooling itself to in-house funding managers, not only consulting. This is an option to keep in mind, not the focus of Round 1.

## 4. Programme landscape: money, projects, effort

Status: **✅ verified** on an official, parliamentary or chamber page; **⚠️ to verify** (secondary source or official page not reachable). Rates are simplified. The guideline text always prevails.

### 4.1 EU

| Programme | Target | What | Money and projects | What an application looks like | Check |
|---|---|---|---|---|---|
| **Horizon Europe** (collaborative R&I, Pillar II) | consortia (as a rule ≥3 partners from 3 countries); firms + research | collaborative research and innovation projects (RIA/IA) on set topics | **€95.5bn** total for 2021–27 **(background)**. By end-2024 **€43.2bn awarded for 15,148 grants**. Germany has the most participations, **~€4.1bn** by end-2023. 2025 success rate **~12%** | Part B (technical description) max **40 pages** (actual costs) or **45** (lump sum) from WP 2026–27, before that 45/50. Plus budget table, consortium data, ethics. Deadline-driven | ✅ [Horizon dashboard data via BAYFOR](https://www.bayfor.org/en/news/latest-news/news-detail/4793-looking-back-three-years-of-horizon-europe-in-figures.html) · [page limits: UKRO](https://www.ukro.ac.uk/news/summary-of-ec-webinar-on-novelties-in-the-2026-2027-horizon-europe-work-programme/) · DE: [BMBF](https://www.bmbf.de/EN/Research/InternationalAffairs/Europe/HorizonEurope/horizoneurope.html) |
| **EIC Accelerator** | start-ups, SMEs (single company) | breakthrough innovation to market: grant **< €2.5m** + equity **€0.5–10m** | **€634m** in 2026. Last round: **121 interviewed → 61 funded** | 3 steps: **short proposal** (12 pages + 10 slides + 3-min video) → **full proposal** (~20-page form, pitch deck, implementation plan, financials, letters of intent, freedom-to-operate analysis, video) → **jury interview** | ✅ [EIC WP 2026](https://eic.ec.europa.eu/eic-2026-work-programme_en) · [EIC results](https://eic.ec.europa.eu/news/61-start-ups-and-smes-secure-eic-support-latest-round-eic-accelerator-2026-02-17_en) · [EIC Accelerator](https://eic.ec.europa.eu/eic-funding-opportunities/eic-accelerator_en) |
| **Eurostars-3** | R&D-performing SMEs in international consortia | market-oriented R&D | 2 cut-offs per year (e.g. 19.03.2026, 10.09.2026). German partners funded by BMFTR, **max. €500k for up to 3 years**; large companies get no German funding. Total budget / German project count **not found** | international proposal + national application | ⚠️ [DLR Eureka](https://www.eureka.dlr.de/?p=574) · [FFG](https://www.ffg.at/europa/ausschreibungen/eurostars3-10) |
| **LIFE – Standard Action Projects (SAP)** | firms, public bodies, NGOs | **demonstration** of environmental and climate solutions (circular economy, nature, climate) | LIFE total **~€5.4bn** 2021–27 **(background)**. 2025 calls **~€600m**, of which SAP: nature **€153.4m**, circular economy **€73m**, climate **€61.5m**; WP 2025–27 **€2.3bn**. Typical project sizes €1–2m+ | page limit set per call (strategic projects SIP: concept note 45 / full proposal 200 pages, for scale). SAP 2025 deadline was 23.09.2025; call 2026 **not yet listed** | ✅ [CINEA LIFE 2025](https://cinea.ec.europa.eu/news-events/news/life-calls-proposals-2025-claim-your-share-eu600-million-and-help-create-sustainable-future-europe-2025-04-24_en) · ⚠️ SAP page limit |
| **Innovation Fund** | mainly **large** firms; SMEs rarely | first-of-a-kind **commercial-scale** clean-tech plants and manufacturing (net-zero technologies) | IF23: **85 projects, €4.8bn**. IF24: **54 projects** signed grants (≈**€2.7bn**, from the press release title). IF25: **358 applications, ~€17.5bn requested vs. €2.9bn budget (6× oversubscribed)**; results expected in late 2026 | very large: technical description, business plan and financial model, GHG-avoidance calculation, maturity proof **(background)**. Years of preparation | ✅ [CINEA 24.03.2026](https://cinea.ec.europa.eu/news-events/news/commission-unlocks-eu27-billion-54-clean-industry-projects-under-innovation-fund-2026-03-24_en) · [EC 29.05.2026](https://climate.ec.europa.eu/news-other-reads/news/2025-innovation-fund-net-zero-technologies-call-attracted-strong-interest-european-industry-over-350-2026-05-29_en) · ⚠️ [€17.5bn: chemxplore](https://chemxplore.com/news/innovation-fund-net-zero-call-applications) |

### 4.2 Federal

| Programme | Target | What | Money and projects | What an application looks like | Check |
|---|---|---|---|---|---|
| **ZIM** (BMWE) | SMEs + research partners | single and cooperation R&D projects, networks; open topic | **~€3.78bn for 22,631 projects** in 2019–2025 (~€540m and ~3,200 projects per year). Budget **€558.4m (2026)**, planned **~€539m (2027)**. **Application stop since 07.07.2026** because demand rose sharply from Q4 2025 | online forms + project description on a **binding template**; decision in ~3 months | ✅ [hib 426/2026](https://www.bundestag.de/presse/hib/kurzmeldungen-1182112) · [hib 695/2026](https://www.bundestag.de/1211022) · [IHK Dresden](https://www.ihk.de/dresden/servicenavigation/presse-publikationen/meldungen/antragsstopp-zim-7111058) |
| **Forschungszulage** (R&D tax credit) | all firms with R&D | **25%** of eligible costs, SMEs **35%**; assessment base **€12m** → max **€3m** (SMEs **€4.2m**); 20% overhead flat rate from 2026 | expected volume **~€4bn per year** after the 2026 extension (ZEW). **~20,300 firms** had applied for a BSFZ certificate by end of Aug. 2025; **~79%** of projects positive. SMEs ≈**48%** of potential volume | 2 steps: **BSFZ certificate** (online form with project description, free of charge) → claim at the **tax office**. Possible retroactively | ✅ [DIHK](https://www.dihk.de/de/serviceportal/fuer-gewerbetreibende-unternehmer/recht-regeln-und-sicherheit/mehr-foerderung-fuer-innovationen--141676) · [ZEW policy brief](https://ftp.zew.de/pub/zew-docs/policybrief/de/pb09-25.pdf) · ⚠️ [PNO on evaluation](https://www.pnoinnovation.com/de/publikationen/evaluation-der-forschungszulage/) |
| **KMU-innovativ** (BMFTR) | SMEs, cutting-edge research | single and collaborative R&D in technology fields (ICT, medical technology, photonics/quantum, production…) | **no aggregate figure found**. Example: medical technology line **€30m per year** | 2 stages: **project sketch** via easy-Online → full application on invitation; fixed cut-off dates | ⚠️ [FDB Medizintechnik](https://www.foerderdatenbank.de/FDB/Content/DE/Foerderprogramm/Bund/BMBF/kmu-innovativ-medizintechnik-bund-86930.html) |
| **8th Energy Research Programme** (BMWE/BMFTR, PtJ) | firms + research | applied energy research, 5 missions | 2025: **~€1.5bn** federal energy research in total; project funding **€973m for 6,434 ongoing projects**; **~1,232 new projects** (other source: 1,214 projects / €646m) | calls with deadlines; sketch → full application | ✅ [Bundesregierung](https://www.bundesregierung.de/breg-de/aktuelles/energieforschungsbericht-2453570) · [hib 775/2026](https://www.bundestag.de/presse/hib/kurzmeldungen-1222656) · ⚠️ [solarserver](https://www.solarserver.de/2026/09/24/bundesbericht-energieforschung-2026-vorgelegt/) |
| **DBU** project funding | focus SMEs; also research | innovative environmental projects with model character; firms **up to 50%** | **€52.9m (2024)**, €57.1m (2023); target **€60–70m from 2026** | **sketch of 3–10 pages** at any time → full application | ✅ [DBU PM 088/2025](https://www.dbu.de/app/uploads/dbu-media-jpk-2025-pm-088-2025-jpk-finanzen.pdf) · [DBU PM 066/2026](https://www.dbu.de/app/uploads/dbu-media-2026-pm-066-2026-dbu-jpk-finanzen.pdf) |
| **UIP** (Environmental Innovation Programme, BMUKN/KfW/UBA) | firms, SMEs preferred | **first large-scale demo plants** of environmental technology; grant up to €7.5m or interest subsidy | **733 pilot projects** since 1979; **99 projects in 2017–2023** (~14 per year). Not combinable with other federal/state grants | sketch at any time → invitation to full application | ✅ [UBA 40 years](https://www.umweltbundesamt.de/presse/pressemitteilungen/40-jahre-innovative-ideen-fuer-mehr-umweltschutz) · [UBA evaluation 2026](https://www.umweltbundesamt.de/publikationen/evaluation-des-umweltinnovationsprogramms) |

*Note:* the federal innovation voucher **go-inno** has ended, but some third-party databases still list it as "ongoing". This is a real example of stale data (risk R4) ([BMWE dossier](https://www.bundeswirtschaftsministerium.de/Redaktion/DE/Dossier/Innovationspolitik/forschung-und-innovation-in-kmu-foerdern.html)).

### 4.3 State level: Thuringia (Thüringer Aufbaubank, TAB; applications via the EFRE portal)

Thuringia's company-facing R&D and innovation funding runs through two programme families, both co-financed from the EFRE (§2.4):
- **FTI-Thüringen**, with the guidelines TECHNOLOGIE, PERSONEN and TRANSFER;
- **InnoInvest**.

| Programme | What it is for | Grant and access | Money and projects | Check |
|---|---|---|---|---|
| **Thüringen FuE individuell** (FTI-Thüringen TECHNOLOGIE) | An SME or a business-oriented research institute runs its **own R&D project** in Thuringia. | **Small firms:** up to **70%** for industrial research and **45%** for experimental development. **Medium firms:** 60% / 35%. **Cap:** the TAB currently grants up to **€1m** per project; the guideline allows up to €2.5m. **Rolling applications.** | TECHNOLOGIE overall, projects starting 2023–25: **397 projects, €135.9m** (RIS monitoring, TAB data) | ✅ [FDB](https://www.foerderdatenbank.de/FDB/Content/DE/Foerderprogramm/Land/Thueringen/fti-thueringen-technologie.html) · guideline 14.12.2022, amended 19.02.2024 |
| **Thüringen Verbund** (FTI-Thüringen TECHNOLOGIE) | Larger **joint R&D projects** of at least two firms, or of a firm and a research institute (at least one SME). | **Industrial research:** up to 80% (small) / 75% (medium) / 65% (large). **Experimental development:** up to 60% / 50% / 40%. **Cap:** up to **€7.5m** per joint project. **Competition calls only:** open-topic and themed calls, e.g. 2023 "decarbonisation", 2024 "technological sovereignty". | 78 joint projects with 120 firms started from the 2022–24 calls | ✅ [FDB](https://www.foerderdatenbank.de/FDB/Content/DE/Foerderprogramm/Land/Thueringen/fti-thueringen-technologie.html) · RIS monitoring |
| **Thüringen Verbund Dynamik** (FTI-Thüringen TECHNOLOGIE) | Several partners **jointly develop a technical solution**, e.g. a machine builder and a university; small, fast joint projects in experimental development. **At least 60%** of the requested costs must be incurred by the companies *(per TAB; not stated in the guideline itself)*. | **Small firms** up to **60%**, **medium** up to 50%, **large** up to 40%. **Research institutes:** up to 100% for non-economic activity. **Cap:** up to **€500k** grant per joint project. **Rolling applications.** | 52 joint projects with 56 firms started by end of 2025 | ✅ [FDB](https://www.foerderdatenbank.de/FDB/Content/DE/Foerderprogramm/Land/Thueringen/fti-thueringen-technologie.html) |
| **Innovation vouchers** (FTI-Thüringen TECHNOLOGIE) | **InnoPrepare:** external preparation of an R&D consortium, especially for **federal and EU applications**. **InnoSecure:** technical IP rights. **InnoCreate:** external services on the way to a market-ready product, e.g. design or model building. | For SMEs up to **50%** each; for research institutes up to 100% for InnoPrepare. Since 2026 InnoPrepare is capped at **€100k grant per applicant and calendar year**. The former voucher **InnoDecide** (feasibility studies) **closed in January 2026**. *(Both 2026 changes per TAB; the guideline of 12/2023 still lists InnoDecide.)* | not published separately | ✅ [FDB](https://www.foerderdatenbank.de/FDB/Content/DE/Foerderprogramm/Land/Thueringen/fti-thueringen-technologie.html) · ⚠️ 2026 changes to verify |
| **FTI-Thüringen PERSONEN** | An SME hires a **qualified person** for R&D or innovation. There are also company scholarships ("Thüringen-Stipendium") for students and doctoral candidates, and funding for research groups at institutes. | **Innovative staff:** **€2,000 per month** for at most 24 months, i.e. **€48,000** per new hire (permanent, full-time, university degree). **Scholarships:** up to €600 per month for students and €1,200 for doctoral candidates. **Research groups:** 100%, deadline-based. Applications via the TAB portal. | Research groups 2023–25: **69 projects, €34.4m** (RIS monitoring) | ✅ [FDB](https://www.foerderdatenbank.de/FDB/Content/DE/Foerderprogramm/Land/Thueringen/fti-thueringen-personen.html) |
| **InnoInvest** | An SME invests in **machines, equipment or capitalisable intangible assets** that are an innovation **for the company itself**, e.g. a substantially improved production process. Digitalisation and decarbonisation (≥ 25% savings) also qualify. | **Investment:** **€5,000 to €1m**. **Grant:** a **lump sum in 10 steps**, from €2,500 up to **€200,000** (≈ 20–25%). The step is set by the cheapest comparative offer, and the proof of costs is simplified. **Timing:** start at the earliest one day after the application; rolling applications via the EFRE portal. **Combinable** with the "Thüringen-Dynamik – innovativ" loan. | not published separately | ✅ [TAB guideline]( https://dokumente.aufbaubank.de/11307-InnoInvest-Richtlinie.pdf) · [TAB funding principles, status 24.11.2026](https://dokumente.aufbaubank.de/11306-InnoInvest-Foerdergrundsaetze.pdf) |

**What this means for the consultancy:**
- **Matching:** Thuringia offers a full ladder for SMEs:

  `voucher → own R&D project → joint project → new R&D staff → innovative investment`

  The right rung depends on the project, the firm size and whether a partner exists. Consultants know this ladder; for SMEs, the website quick check (UC2) can show it as a door-opener.
- **Campaigns:** Thüringen Verbund (competition calls) and the research groups (deadlines) are typical triggers for client campaigns (UC3).
- **The state even pays for preparing federal and EU applications** (InnoPrepare). For a consultancy, this is a direct lever on the EU gap shown in the data analysis.
- **Partly out of scope:** InnoInvest is investment funding. It sits at the edge of our R&D scope, but it is included because it requires an innovation and is often the next step after an R&D project.
- **Volume:** the total budget for FTI-Thüringen is not published per guideline. Projects and grants come from the state's RIS monitoring (start 2023–25; [LEG Thüringen](https://www.leg-thueringen.de/fileadmin/user_upload/leg_portal/downloads/wirtschaftsfoerderung/RIS-Monitoring_FuE-Aktivitaeten_2023-2025.pdf)). The EFRE programme behind it has **~€1.09bn** for 2021–27 across all priorities.

### 4.4 What the numbers mean

- **Scale:** per year, roughly **€0.5bn** goes into ZIM, **~€1bn** into federal energy research project funding, and a potential **~€4bn** into the Forschungszulage. Germany wins **>€1bn per year** from Horizon Europe *(estimate from ~€4.1bn over 2021–23)*. The pool is large, and the Forschungszulage is now the **largest single instrument**.
- **Effort varies hugely:** from a 3–10-page DBU sketch to a 40-page Horizon Part B with a consortium, and multi-year Innovation Fund applications. **Effort per € of funding** is the right metric for the consultancy's portfolio.
- **Two kinds of programmes need two kinds of AI.** *Open* programmes (ZIM when open, Forschungszulage, DBU, UIP sketch, FTI-Thüringen FuE individuell and Verbund Dynamik, InnoInvest) raise the question "which programme fits this project?". Consultants answer it themselves; for SMEs it is the website quick check (UC2). *Call-based* programmes with deadlines (Horizon, EIC cut-offs, Eurostars, KMU-innovativ, energy research, LIFE SAP, Innovation Fund, Thüringen Verbund calls) raise two questions: "which clients fit before the deadline?" (client campaigns, UC3) and "what exactly does the call require?" (application copilot, UC1).
- **Programme status is data too.** The ZIM stop shows that "open all year" can change overnight. The radar must track **open / stopped / reopened**, not only deadlines.
- **Stacking and exclusion rules are hard rules for code, not for the LLM.** Examples: UIP cannot be combined with other grants; starting before the application excludes funding; the Forschungszulage cannot be claimed for costs that are already grant-funded **(background)**.
- **Sources contradict each other** (FTI-Thüringen caps, energy research project counts). That is why every answer must cite the guideline and show a "valid as of" date (risk R4).
- **MVP scope (12 programmes):** ZIM, Forschungszulage, KMU-innovativ, Energy Research, DBU, UIP, FTI-Thüringen TECHNOLOGIE (FuE individuell, Verbund, Verbund Dynamik, vouchers), EIC Accelerator, Eurostars, Horizon Europe (selected clusters), LIFE SAP, Innovation Fund.

## 5. How the market is changing right now

| Trend | Evidence | Effect on the consultancy |
|---|---|---|
| **Tight budgets for grants** | ZIM application stop since 07.07.2026; ZIM 2027 planned at ~€539m vs. €558.4m in 2026; earlier stop in Oct. 2021 ([hib 695/2026](https://www.bundestag.de/1211022), [idw](https://idw-online.de/en/news874708)) | The ZIM pipeline is blocked, so clients have to be moved to other programmes. Knowing the alternatives becomes more valuable |
| **Shift to the tax credit** | Forschungszulage extended from 2026, expected volume ~€4bn per year ([ZEW](https://ftp.zew.de/pub/zew-docs/policybrief/de/pb09-25.pdf)) | Growing, uncapped market, but standardised and price-sensitive. Specialist boutiques and tax firms are moving in |
| **Rising competition for EU money** | Horizon success rate ~12%, some calls +80% proposals; Innovation Fund IF25 6× oversubscribed | More rejected proposals per approval, so quality per application matters more |
| **Simplification** | Horizon Part B 45 → 40 pages, lump sums; EIC full proposal shortened; two-stage sketch procedures; overhead flat rates; Innovation Freedom Act planned | Less pure writing work. Value moves to **strategy, fit and compliance** |
| **Consolidation** | Banhoek Consulting (Forschungszulage) part of PNO since June 2026 ([Seedwise](https://www.seedwise.de/blog/foerdermittelberatung-anbieter-ueberblick-2026), *vendor*) | Large players buy specialists, so a mid-sized firm needs a clear profile |
| **AI on both sides** | §6.3 | Commoditisation of search and first drafts |
| **Next EU framework (2028–34)** | Germany is already positioning on the successor programme ([German positions](https://era.gv.at/public/documents/5458/German_positions_on_Horizon_Europe_2028-2034.pdf)) | New rules from 2028 will make knowledge go stale again |

## 6. Competition

### 6.1 Number of providers and market size

- **There is no official count** of funding consultancies in Germany. The title is not protected and there is no register or trade association with market figures. Market size and market shares are **not public**.
- **Rough fee pool, illustrative *estimate* to validate:** ZIM ~€540m per year × 50% consultant-supported *(hypothesis)* × 10% fee ≈ **€27m per year**. Forschungszulage ~€4bn × 30% consultant-supported *(hypothesis)* × 15% fee ≈ **€180m per year**. The tax credit is probably the **largest fee pool**, which explains why so many new entrants target it.

### 6.2 Provider types

| Type | Examples | Strength | Weakness |
|---|---|---|---|
| Free public advice | Federal funding advisory service "Forschung und Innovation", IHK/HWK, state agencies, NCPs (e.g. NKS KMU for Horizon) | free, neutral | does not write applications |
| Big Four | KPMG, PwC, EY, Deloitte | tax + audit, large clients | expensive, focus on the Forschungszulage for corporates |
| International funding specialists | PNO Innovation, Leyton, Ayming | EU reach, own tools (PNO Wheesbee) | less regional depth |
| Generalists (Germany) | **EurA** (reference profile), Deutsche Fördermittelberatung, Subventa, Hammer & Brücher, Steinbeis centres | broad programme coverage, regional presence | **this is Chleo's segment**, squeezed from both sides |
| Boutiques / Forschungszulage specialists | Seedwise, Grantonomy, innoscripta (platform Clusterix), Clever Funding, BeFunded | fast, success-fee only, software-based | one programme |
| Tax firms | regional tax advisers | trusted client relationship, tax law | little R&D programme knowledge |
| AI platforms | Reflecta Fördermittelkompass, FörderBase, Grantific | cheap, scalable | no client trust and no liability (see `opportunities_risks.md`) |

Sources: provider types from [Seedwise](https://www.seedwise.de/blog/foerdermittelberatung-anbieter-ueberblick-2026) and [Grantonomy](https://www.grantonomy.de/forschungszulage-beratung-vergleich) (both *vendors* and parties in the market).

### 6.3 How AI is changing the market: the signs are already visible

**AI tools already on the market** (pages read 26–27.11.2026; all figures are *vendor* statements)

| Tool | Who | Search / matching | Alerts | Drafting | Project mgmt | Coverage / numbers | Price |
|---|---|---|---|---|---|---|---|
| **Reflecta Fördermittelkompass** | Reflecta gGmbH, DE (non-profit, co-funded by BMWE and DSEE) | ✅ AI matching | ✅ | ✅ AI-guided drafting | client management for consultants ("Navigator") | **>13,000** programmes DE/AT/EU (~600 EU) | Basic **€75**, Pro **€150**, Navigator **€285** per month (lower rates €35/60/95, probably non-profit); 14-day trial ([Reflecta](https://foerdermittelkompass.reflecta.org/)) |
| **FörderBase** | FörderBase, DE (EU hosting) | ✅ AI matching + eligibility check (free) | ✅ deadline reminders | ✅ "KI-Antragsassistent" (paid) | ✅ Gantt, Kanban, budget (Professional) | **>3,200** active programmes (federal, state, EU, foundations) | from **€14–19 per month** (Starter) to **€149–199+** (Enterprise); the page shows inconsistent prices ([FörderBase](https://www.foerderbase.de/funktionen)) |
| **Grantific** | Grantific B.V., NL (Catalyze + Brainial, launched 03/2026) | matching and partner matchmaking **"coming soon"** | — | ✅ AI grant writing + research assistant | shared workspace | "save over 60% of time"; Catalyze >€2bn secured for clients | demo only ([Grantific](https://www.grantific.com/)) |
| **Wheesbee** | PNO Innovation (NL/EU) | ✅ funding + technology intelligence | — | — | portfolio management | +700 funding opportunities, +2m funded projects, +440m patents/papers | demo only |
| **Innovation Pulse** | PNO Innovation | curated report, not a tool | monthly updates | — | — | — | **€2,500 per year** |
| **GrantonomyOS** | Grantonomy GmbH, DE (Forschungszulage) | — | — | ✅ "application copilot" for BSFZ descriptions | GoBD-compliant time recording, audit simulation | 80+ approved projects | 100% success fee, no fixed fee ([Grantonomy](https://www.grantonomy.de/)) |
| **innoscripta / Clusterix** | innoscripta, DE (Forschungszulage) | — | — | platform-based documentation | ✅ | — | not checked (page not readable) |
| **Proposia** | Proposia (country not stated) | — | — | ✅ generates research proposals from a past project + new call (Horizon, ERC, NIH, NSF…); review, consortium merge, resubmission | — | claims "#1 of 12 AI systems" on its own benchmark | free first run ([Proposia](https://proposia.ai/)) |
| **Maybe\*** (JMJW case) | Maybe\*, UK | buyer research | — | ✅ stage-based bid agents | — | **32–40 h of ~160 h saved (20–25%)** per proposal | not shown ([case study](https://www.maybetech.com/case-studies/jmjw)) |
| **Förderlotse Wachstumsstärke** | GTAI + AWE for BMWE/BMZ (public) | ✅ AI-supported search | — | — | — | foreign trade and development funding, **not R&D**: a sign that the public sector also uses AI search | free ([IHK Halle](https://www.ihk.de/halle/ihr-unternehmen-unsere-serviceangebote/international/aussenwirtschaft-aktuell/aussenwirtschaftsfoerderung/plattform-foerderlotse-wachstumsstaerke-7063826)) |
| **General chatbots** (ChatGPT, Claude, Copilot…) | — | partly | — | ✅ first drafts | — | used by SMEs for DIY applications *(hypothesis → interviews)* | €0–30 per month |
| *grantbite* | — | — | — | — | — | found in search, page not readable | not checked |

**Five patterns:**
1. **Matching is becoming free.** FörderBase matches for free, and Reflecta costs €75–285 per month. "Which programme fits?" is no longer billable on its own.
2. **Drafting is being automated.** Copilots exist for Forschungszulage descriptions (GrantonomyOS) and research proposals (Proposia, Grantific). Grantonomy writes that, depending on the provider, BSFZ project descriptions are written by experienced consultants, junior teams "or mostly by a language model" ([Grantonomy](https://www.grantonomy.de/forschungszulage-beratung-vergleich)). The only external savings figure is **20–25% of proposal time** (Maybe\*).
3. **Hybrid models: consultancy plus platform.** Examples are Grantific, PNO Wheesbee and innoscripta Clusterix. Expertise becomes a feature on top of the software.
4. **More proposals for the same money.** Demand rose sharply (ZIM from Q4 2025, Horizon some calls +80%, Innovation Fund 6×). It is a *hypothesis* that AI-written proposals contribute. Either way, funders react with **sketch stages, shorter page limits and stricter selection**. In that environment, generic AI text no longer stands out.
5. **What AI does not replace:** judgment on fit and chances, consortium building, liability for correct statements (§ 264 StGB), and compliant accounting after approval. **The value moves from writing to judgment and compliance.**

**So what for Chleo:** the generalist mid-sized consultancy is under pressure from cheap platforms below and from large networks above. The way out is to use AI for search and first drafts, reinvest the saved time in judgment, quality and post-award compliance, and show clients **transparently** how AI is used. That is the logic behind **Glasbox**.

### 6.4 Five forces (summary)

| Force | Strength | Why |
|---|---|---|
| Threat of new entrants | **high** | no protected title, low capital needs, AI lowers the cost of entry |
| Threat of substitutes | **rising** | in-house funding managers at frequent applicants (§3.4), AI platforms, DIY with general chatbots for simple programmes, free public advice |
| Buyer power | **medium** | SMEs compare success fees; but switching mid-project is costly |
| Supplier power (senior consultants) | **high** | programme knowledge is scarce and tied to people |
| Rivalry | **high**, consolidating | Big Four, international specialists, boutiques |

## 7. Where the time goes: the problem

| Signal | Evidence | Status |
|---|---|---|
| Programme landscape is large and changes (new ZIM guideline 2025, ZIM stop 2026, Forschungszulage extended 2026, new Horizon page limits) | §4, §5 | sourced |
| Writing a proposal takes **~160 hours**; AI agents saved **32–40 h (20–25%)** at a UK consultancy | [Maybe\* / JMJW](https://www.maybetech.com/case-studies/jmjw) | sourced, *vendor* |
| Post-award reporting and accounting tie up a large share of consultant time | — | **hypothesis H5** → interviews |
| Many first-contact leads never become an application | — | **hypothesis H1** → interviews |
| Writing is the bottleneck that limits applications per consultant | — | **hypothesis H2** → interviews |
| Relevant calls for existing clients are found late | — | **hypothesis H3** → interviews |
| Small projects are rejected as unprofitable | — | **hypothesis H4** → interviews |

**Problem statement (draft):**
> A medium-sized R&D funding consultancy sells scarce senior-consultant time. Demand for R&D funding is rising faster than the budgets (ZIM application stop 2026, Horizon success rates ~12%, Innovation Fund 6× oversubscribed), and the rules keep changing. Consultants spend a large share of their time reading guidelines, drafting applications and doing post-award paperwork (*estimate*: tens of hours per application; external anchor: ~160 h per proposal). This caps how many clients they can serve and makes small projects unprofitable. At the same time, AI platforms are turning programme search and first drafts into commodities, while clients distrust AI because of unclear legal consequences and data protection. So any AI the consultancy uses has to be transparent by design.

## 8. Why now

1. **Budget squeeze in grants and growth in the tax credit.** The ZIM stop and cuts, set against the Forschungszulage at ~€4bn, change the portfolio mix this year.
2. **Rising competition for funding.** More applications and falling success rates mean quality per application matters more.
3. **Changing rules.** New ZIM guideline (2025), reorganised ministries (BMFTR, BMWE), new Horizon templates (2026–27) and the next EU framework from 2028 all make knowledge go stale faster.
4. **Disintermediation.** Free AI matching and AI drafting copilots exist already (§6.3). Consultancies that do not adopt AI will be undercut on price for standard work.
5. **Client expectations.** Innovative SMEs adopt AI fastest: **53%** of firms with their own R&D use AI vs. 20% of all SMEs ([KfW Fokus 533](https://www.kfw.de/PDF/Download-Center/Konzernthemen/Research/PDF-Dokumente-Fokus-Volkswirtschaft/Fokus-2026/Fokus-Nr.-533-Februar-2026-KI-Mittelstand.pdf)). Clients will expect AI from their advisers, and a transparent explanation of how it is used.

### 8.1 AI readiness of the client segment

| Fact | Number | Source |
|---|---|---|
| German companies (10+ employees) using AI, 2024 | **20%** (2023: 12%); medium-sized firms (50–249): **28%** | [Destatis PM 444, 25.11.2024](https://www.destatis.de/DE/Presse/Pressemitteilungen/2024/11/PD24_444_52911.html) |
| Reasons for **not** using AI | lack of knowledge 71%, **unclear legal consequences 58%**, **data protection 53%**, data quality 45%, cost 28% | same |
| SMEs using AI (KfW, 2025 wave) | **20%** (~780,000 firms); firms with own R&D: **53%** | [KfW Fokus 533](https://www.kfw.de/PDF/Download-Center/Konzernthemen/Research/PDF-Dokumente-Fokus-Volkswirtschaft/Fokus-2026/Fokus-Nr.-533-Februar-2026-KI-Mittelstand.pdf) |
| Share of innovative SMEs | fell by 4 percentage points to **39%** | [KfW Fokus 520](https://www.kfw.de/PDF/Download-Center/Konzernthemen/Research/PDF-Dokumente-Fokus-Volkswirtschaft/Fokus-2025/Fokus-Nr.-520-November-2025-Innohemmnisse.pdf) |

The top barriers (unclear legal consequences, data protection, lack of knowledge) are trust barriers. They put **Chleo's "black box" fear** into numbers.

## 9. Data

### 9.1 Datasets (four checks from the brief)

| Dataset | Use in the project | Fits the company? | Big & clean enough? | Needed columns? | Allowed to use? |
|---|---|---|---|---|---|
| **Förderkatalog des Bundes** (federal funded projects) | Dashboard: where R&D funding flows (state, programme, topic, year); projects ending soon = follow-on leads | ✅ exactly the consultancy's market | ✅ >300,000 projects from six federal ministries ([Förderkatalog](https://foerderportal.bund.de/foekat/jsp/StartAction.do)) | ⚠️ fields include recipient, postcode, title, funds by year, programme, ministry, project executing agency ([Stifterverband 2026](https://www.stifterverband.org/sites/default/files/2026-05/neue_datenbasis_zur_evaluierung_der_fue-foerderung_von_unternehmen_in_deutschland.pdf)). **Export format to confirm** | ⚠️ public search; terms of reuse to confirm |
| **ZIM statistics** (Bundestag answers) | Dashboard: size and trend of the flagship SME programme, incl. the 2026 stop | ✅ | small but official | ✅ year, projects, volume | ✅ public parliamentary documents |
| **CORDIS** (EU-funded projects) | Dashboard: German SME participation in Horizon/EIC; partner scouting later | ✅ | ✅ | ✅ participants, country, funding | ⚠️ open-data licence to confirm ([CORDIS](https://cordis.europa.eu/about/en)) |
| **EU Funding & Tenders portal** | n8n POC: live feed of new calls (Horizon, EIC, LIFE, Innovation Fund) | ✅ | ✅ | ✅ | ⚠️ API terms to confirm |
| **Programme guidelines** (official publications) | RAG knowledge base for match + copilot (12 programmes, §4.4) | ✅ | small, high quality | full text | ✅ official publications |
| **Synthetic data** (labelled "synthetic") | ~50 project briefs from fictional SMEs, ~50 client enquiries, a synthetic lead funnel | ✅ | generated | designed | ✅ |

The Förderdatenbank des Bundes (programme database) has **no bulk download or API** ([foerderdatenbank.de](https://www.foerderdatenbank.de/FDB/DE/Home/home.html)). We use it only to select programmes by hand.

### 9.2 Data caveats

- The Förderkatalog is **not complete**. It contains only projects released by six federal ministries, no state, EU or foundation funding, and projects appear at the earliest 60 days after approval. The Forschungszulage is not in it at all (it is tax data).
- Complete company matching is "not optimally possible" because identifiers are missing ([Stifterverband 2026](https://www.stifterverband.org/sites/default/files/2026-05/neue_datenbasis_zur_evaluierung_der_fue-foerderung_von_unternehmen_in_deutschland.pdf)), so company-level conclusions stay cautious.
- There is no public data on consultancies' internal processes, fees or market shares. Time, funnel and fee figures are **estimates** to be validated in interviews and the pilot.

## 10. Interviews (to be added)

| # | Role | Date | Key quote | Supports / rejects |
|---|---|---|---|---|
| 1 | *(former colleague, consultant)* | | | H1–H5 |
| 2 | *(SME managing director who applied for funding)* | | | |
| 3 | *(chamber / economic development)* | | | |

Interview guide ("Mom Test"): ask about past behaviour, not opinions about the idea.
- "Tell me about the last lead that did not become an application."
- "Where does your time go in a normal week, before and after approval?"
- "What did you do with your ZIM clients after the application stop?"
- "When did you last miss a relevant call?"
- "Have you or your clients used ChatGPT or a funding platform for an application? What happened?"

## 11. Summary for Chleo

- **Germany spends €137bn a year on R&D (3.17% of GDP); two thirds come from business.** Funding programmes aim to push business R&D, especially in SMEs, towards the 3.5% target.
- **Parliament sets the money, ministries write the guidelines, Projektträger carry them out.** The Forschungszulage is the exception: a law, open to every topic, with no budget cap and possible retroactively. Grants are usually thematic or competitive and always require the application before the project starts.
- **The state pays for private R&D because markets underinvest in it** (spillovers, financing constraints). Because it is taxpayers' money and state aid, it comes with budget law, EU state-aid rules and competitive selection, which produce bureaucracy.
- **That bureaucracy plus the fragmented funding landscape is why consultancies exist**: firms apply rarely, consultants apply every week and carry the risk with success fees.
- **The money is large**: ~€0.5bn per year for ZIM, ~€1bn for federal energy research, a potential ~€4bn for the Forschungszulage, and more than €1bn per year from Horizon Europe for Germany *(estimate)*.
- **The market is changing**: grant budgets are tight (ZIM stopped), the tax credit is growing, competition for EU money is rising, and the market is consolidating.
- **AI turns search and first drafts into commodities.** Value moves to judgment, quality and compliance. Our answer is **Glasbox**: an AI that shows its sources, keeps data in the EU and never decides alone, so senior consultants spend their time where clients still pay for it.
