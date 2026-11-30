# Use cases: AI for an innovation & funding consultancy (Erfurt)

*Glasbox – Round 1. Client: Chleo, CEO of a ~100-person R&D and innovation funding consultancy (fictional, modelled on the public profile of the segment), office in Erfurt, Thuringia.*

This file describes the **three use cases selected for Round 1**, ranked by priority. Figures marked *hypothesis* are assumptions to validate with Chleo's team (see `opportunities_risks.md`). Competitor information comes from vendor pages and is not independently verified.

---

## 0. Design principle: built for experts, not for beginners

Chleo's consultants have done this work for up to 20 years. They know which programme fits a project after five minutes. **An AI that tells them "your top 3 programmes are …" would make them roll their eyes, and they would find its mistakes.** That would destroy trust on day one, exactly what Chleo fears ("AI is a black box").

So every use case follows three rules:

1. **AI takes the tedious work, the expert keeps the judgment.** AI extracts, structures, checks, drafts and screens. The consultant decides on programme, strategy and story.
2. **Show sources, not opinions.** Every AI output points to where it came from: the guideline section, the call document, the client record. A consultant can check it in seconds.
3. **Programme suggestions go to clients only as a door-opener.** In the website quick check (UC2), the result always ends with "an experienced consultant will call you". In client campaigns (UC3), the consultant picks the programme; the AI only finds which clients fit and why.

---

## 1. Overview and ranking

| Rank | Use case | Who uses it | Main benefit | Benefit per year *(hypothesis)* | Effort | Similar AI applications exist? |
|---|---|---|---|---|---|---|
| **1** | **Application copilot (LIFE SAP + ZIM)** | Proposal writers | Largest time block in the business; cheaper packages open new segments | ≈ 3,300 h ≈ **€250k** time (30% case) + new LIFE clients; pilot target: ZIM 6 → 1 consultant day | Medium–high | **Yes**, several (Grantific, Proposia, WinGrants.ai, GrantBite, Reflecta) – none with an expert review layer for these two programmes |
| **2** | **Funding quick check for the website (lead magnet)** | SMEs (prospects) | New qualified leads; every lead gets a call from an expert | ≈ 12 extra contracts ≈ **€100k** fee revenue | Low–medium | **Yes**, many free matching tools (FörderBase, Fördermittel KI-Agent, FördermittelNAVI) – our edge is the expert callback |
| **3** | **Client campaigns: which existing clients fit a programme** | Consultants, account managers, marketing | Follow-up projects from the existing client base; campaigns in days instead of weeks | ≈ 6 campaigns × 4 projects ≈ **€240k** fee revenue + ≈ 100 h list work | Low–medium | **Partly**: client-facing reports and alerts (PNO Innovation Pulse, Wheesbee, Reflecta), generic CRM AI (HubSpot, Salesforce) – no tool that screens a consultancy's own client base against a programme |

*Rate used: €75 per hour (fully loaded internal cost, hypothesis).*

**Why this order:**
- **UC1** attacks the biggest block of work: writing takes an estimated 35–45% of consultant time (hypothesis H2). It also changes the business model. A large LIFE proposal is quoted at around **€36–40k plus success fee** in practice (anonymised quote). Fewer and fewer clients accept that in the age of AI. A faster, AI-supported process makes a package at roughly a third of that price viable.
- **UC2** brings new clients and answers the trend that SMEs try to apply themselves with free AI tools (`sector_research.md` §3.4).
- **UC3** turns the existing client base into a pipeline. 69% of company projects go to firms with more than one project (own analysis of the Förderkatalog), so existing clients are the most likely buyers. It is ranked third because its value depends on the quality of the CRM data.

**How they connect:**

```
Website quick check (UC2) ──► new lead ──► first meeting with a consultant ──► client record in CRM
                                                                                     │
New call / programme change ──► client campaign (UC3): which clients fit? ◄──────────┘
                                         │
                                         ▼
                         application copilot (UC1) writes the proposal
```

---

## UC1 · Application copilot for LIFE SAP and ZIM (rank 1)

### Problem
- Writing applications is the **largest time block** in a funding consultancy *(hypothesis H2)*. A large EU proposal takes several hundred hours.
- **LIFE SAP** (EU Standard Action Projects for environment and climate) is attractive, but expensive to write. A practice quote is about **€36–40k plus success fee**. Many SMEs decline at that price.
  - **Why it is expensive:** SAPs are **single-stage**. There is no short concept note first; applicants submit the **full proposal** straight away.
    - Part B, the technical description, can run to **up to 120 pages**. It covers relevance, impact, implementation with work packages, and resources.
    - The work plan must include a **mandatory work package** "Sustainability, replication and exploitation of project results".
    - Source: call document LIFE-2026-SAP-ENV; application form LIFE SAP/OAG ([call document](https://ec.europa.eu/info/funding-tenders/opportunities/docs/2021-2027/life/wp-call/2026/call-fiche_life-2026-sap-env_en.pdf), [application form](https://ec.europa.eu/info/funding-tenders/opportunities/docs/2021-2027/life/temp-form/af/af_life-sap-oag_en.pdf)).
    - Only the *strategic* LIFE projects (SNAP/SIP) use a two-stage procedure with a concept note.
  - **Timing:** the 2026 SAP deadline was 22.09.2026, with results expected in February/March 2027. If the usual pattern holds, the next call opens in spring 2027 with a deadline in autumn 2027 (to be confirmed). That leaves a preparation window now.
- **ZIM** (the federal SME innovation programme) is the opposite: standardised, high volume, smaller amounts.
  - Since **07.07.2026 new ZIM applications are stopped**. The ministry aims to reopen in **early 2027**, depending on the 2027 budget. International ZIM calls are exempt ([BTU](https://www.b-tu.de/transfer/aktuelles/ansicht/31904-zim-befristeter-antragsstopp-seit-dem-7-juli-2026), [IHK Dresden](https://www.ihk.de/dresden/servicenavigation/presse-publikationen/meldungen/antragsstopp-zim-7111058)).
  - **When ZIM reopens, the first ones ready will be served first.** A copilot lets the team prepare a backlog of near-ready ZIM drafts now.
- Experienced writers spend much of their time on **tedious, repetitive parts**: reading the call, checking requirements, keeping budget, work packages and timeline consistent, formatting, page limits.

### Vision: human–AI collaboration
The copilot **does not replace the consultant.** It produces a technically sound, source-grounded **first draft** and marks explicitly where expert judgement, extra information or a decision is needed. The consultant spends their time where it matters most for the funding decision, and **remains responsible for the final proposal.**

**Why this split:**
- In a blind comparison, AI drafts were produced in an average of 47 minutes, but experts still scored clearly higher on overall quality: 87.4 vs. 78.2 points (Blege 2026, see `data_analysis.md` §2.8).
- The gap is largest on overall quality (the argument) and smallest on factual accuracy.

### Target workflow (10 steps)
| # | Step | Who | In the PoC? |
|---|---|---|---|
| 1 | Extract relevant information from project documents, interview transcripts and the company's technical material | AI | ✅ The editor maps free-text meeting notes, master data and documents to the outline |
| 2 | Retrieve the applicable guideline, application template and evaluation criteria | AI, from a maintained source library | Partly: ZIM guideline 2025 (11 rules, verbatim) + working outline. FZD template, FAQ and application notes are registered but not yet read in |
| 3 | Map the project information against the requirements | AI | ✅ Parts a–e (10 text sections + checklist + costing), every statement with source document and verbatim quote |
| 4 | Find missing evidence, inconsistencies and open questions | AI + code | ✅ Reviewer (passage + objection + guideline rule) and code checks (quotes, numbers) |
| 5 | Generate a structured, source-grounded first draft | AI | ✅ Full working outline; gaps as `[OFFEN]` |
| 6 | Mark sections that need human judgement or technical clarification | AI | ✅ Objections anchored to the passage; AI ideas kept apart as suggestions for confirmation |
| 7 | Support targeted questions to the client's technical experts | AI drafts, consultant sends | ✅ Prioritised questions with addressee. Nothing is sent automatically |
| 8 | Incorporate the consultant's feedback and corrections | Consultant + AI | – (MVP; prototype in the archive) |
| 9 | Re-check against the requirements and across sections | Code + AI | Partly: the code checks the evidence. The consistency check comes in the MVP |
| 10 | Prepare the final draft for **explicit human approval** | Consultant | – (MVP) |

**Example of a targeted intervention:** the evidence for the claimed technological advance is weak (ZIM requirement A4, guideline 4.1.1). The copilot shows:
- **the affected section:** state of the art and novelty;
- **the criterion:** clearly exceeds the international state of the art;
- **the available evidence:** a quote from the profile;
- **what is missing:** e.g. the benchmark of the best competing solution, with its unit;
- **a concrete question to the client's R&D team;**
- **the impact:** without it, the novelty criterion is at risk, and with it the funding.

The consultant clarifies the point, sharpens the argument and approves the section. The AI then checks that the change is consistent with the objectives, the technical specification and the work plan.

**Not in scope:** submitting, choosing the programme, writing the innovation story without the writer, generating facts or numbers.

**Modular by design:**
- The programme logic sits in exchangeable files: requirements, template structure, evaluation criteria (POC: `n8n/zim_requirements.json`).
- LIFE SAP and other programmes are added as new rule sets, without a new architecture.
- Start: the technical project description for ZIM.

### Human in the loop
The writer chooses the programme and the story, edits every draft and signs off. The client confirms all facts. **The applicant is liable for every statement**: false statements can be subsidy fraud (§ 264 StGB).

### Data
- **POC:** the public ZIM guideline 2025 plus 12 **synthetic** project profiles (`data/synthetic/`). No real client data.
- **Production:** client documents in an approved environment (see compliance).
  - Past applications belong to the clients. They can be used as examples only with consent or anonymised.
  - Own templates, checklists and evaluator feedback can be used freely.

### Value *(hypotheses to validate)*
**Per application: ZIM calculation example** *(illustrative assumptions, client view)*

| | Conventional | Copilot target |
|---|---:|---:|
| Consultant days per application | 6 | 1 |
| Daily rate | €1,250 | €1,250 |
| Consulting fee | €7,500 | €1,250 |
| AI costs (illustrative) | €0 | €100 |
| **Total** | **€7,500** | **€1,350** |

- The result would be 5 consultant days freed and **€6,150 (82%) less** per application. That creates capacity for more applications and leaves more time for strategy and technical depth.
- **What the assumptions are:**
  - The 6 days come from practical experience (the client's recollection of an engagement).
  - The daily rate and the AI costs are illustrative, not validated market averages.
  - **1 day is the pilot target, not a result.**
  - The PoC measured about $0.12 in AI costs for a first draft of the application package a–e (fictional case). A full proposal with several rounds costs more, but stays far below €100.

**Per year: firm view** *(internal cost €75/h, conservative)*
- **Assumptions:** about 120 ZIM-type applications at 60 h each and about 15 large EU applications at 250 h each per year. **30% time saved.**
  - Public anchors:
    - a UK bid consultancy using AI agents saved **20–25% of ~160 h** per proposal (vendor case study, see `opportunities_risks.md`);
    - Blege (2026) estimates 95–97.5% on the *drafting* step alone, against *estimated* manual times.
  - The 30% is therefore the cautious planning case. The 6 → 1 day target (−83%) is the upside that the pilot has to prove.
- **Result at 30%:** ≈ 2,160 h + 1,125 h ≈ **3,300 h ≈ €250k per year**, or about 2 FTE of capacity.
- **New segment:** a LIFE package at roughly €12–15k plus success fee becomes viable for clients who decline €36–40k.
- **ZIM reopening:** with a ready backlog, the consultancy is among the first to submit once the stop is lifted.

### Central hypothesis and evaluation
> **An AI-assisted workflow reduces the total human effort for a ZIM proposal from six consultant days to one, while keeping the quality of a professionally prepared application.**

- **Primary goal:** less total human effort without loss of quality.
- **Secondary goal:** find out whether systematic AI review can even *improve* quality.

| What is measured | How | POC (Round 1) | Pilot / MVP (Round 2) |
|---|---|---|---|
| **Total human working hours**, including information gathering, technical clarification, review and approval | Time log per application, compared with a conventional reference | – | ✅ main metric |
| AI runtime and cost | Traces | ✅ per role (see `n8n/workflow_documentation.md` §8) | ✅ |
| Compliance with programme requirements | Technical reviewer against guideline rules | ✅ objections with guideline reference (PoC v1: 32/32 planted gaps found) | ✅ full proposal |
| Factual accuracy and source traceability | Code: verbatim quotes, numbers only with evidence; reviewer: does the evidence support the claim? | ✅ acceptance test "nothing invented" | ✅ |
| Technical plausibility | Expert review | – | ✅ |
| Consistency of goals, work packages and outcomes | Rules in code + review | Partly: hard rules | ✅ |
| **Overall proposal quality** | **Blind expert comparison** (as in Blege 2026): copilot + 1 day vs. conventional | – | ✅ |
| Issues correctly flagged for human intervention | Planted gaps / expert-confirmed issues | ✅ prioritised questions with addressee (PoC v1: recall 100% on synthetic data) | ✅ real cases |

**Thresholds for the pilot:**
- Total human effort ≤ 1.5 days.
- Blind expert score not significantly below the conventional proposal.
- 0 invented facts.
- ≥ 90% of the issues confirmed by experts are flagged.

**No savings, quality improvements or success rates in this document are verified results.** They are targets and hypotheses until the pilot has measured them.

### Competitors with similar AI applications
| Tool | What it does | Relevance |
|---|---|---|
| **Grantific** | Writing assistant for grant proposals; vendor claims >60% time saved | Closest. Generic, no expert review |
| **Proposia** | Horizon proposals from previous projects | EU focus, not LIFE/ZIM-specific |
| **WinGrants.ai** | AI proposal writing; lists LIFE among supported programmes | Direct competitor for LIFE |
| **SoScience** | EU-funded Horizon drafting and quality check | Research proposals |
| **GrantBite** (DE, founded 2025) | Search, eligibility check, AI drafting | German programmes |
| **Reflecta** | German programme coverage, matching, drafting, alerts (~€1–3k/yr) | Breadth, not depth |
| **Maybe\*** | Bid-writing agents; 20–25% time saved (case study) | Savings anchor |

**Our difference:** this is not "AI writes the proposal". The **experts' process is encoded** (requirements matrix, consistency rules, evaluator check), and every output shows its source.
- Generic AI text is increasingly visible to evaluators: about 40% of Horizon Europe abstracts showed AI-generated content by 2024 ([JRC](https://publications.jrc.ec.europa.eu/repository/handle/JRC146131)).
- Quality and evidence are therefore the differentiator.

### Why not just ChatGPT or Claude in the browser?
A writer can paste a section into a chat today, and should (see the compliance section for which tool). The copilot adds what the chat lacks:
- the **current call documents** with citations;
- **deterministic checks** (budget, rates, page limits);
- the **same structure every time** across 100+ applications;
- an audit trail of who approved what.

### EU AI Act and GDPR
- **AI Act:**
  - AI system: yes.
  - Prohibited: no.
  - **High-risk: no.** Preparing applications for a client is not in Annex III. The nearest category is public authorities deciding on essential public benefits (Annex III 5a), which is not this.
  - Transparency: there is no chatbot facing the public.
  - **Result: minimal risk + Art. 4 AI literacy** (training for writers, in force since 02/2025).
- **Funder rules:**
  - The applicant remains fully responsible.
  - The EU's guidelines on responsible use of generative AI in research recommend **not uploading unpublished or protected content into tools that may reuse it**.
  - Evaluators are explicitly forbidden from using AI tools on proposals.
  - Some funders ask about AI use; check per call.
- **GDPR:**
  - Proposals contain personal data (CVs, names of key staff).
  - Use a business or API tier only, with a **data processing agreement (Art. 28)**, EU region where possible, and no training on inputs.
  - Inform clients in the consulting contract and privacy notice (Art. 13).
  - Retention: delete working copies after the project.
- **Trade secrets and NDAs:**
  - Unpublished technology, patent plans and financials are trade secrets. Their protection requires "appropriate confidentiality measures" (GeschGehG), and free consumer tools put that at risk.
  - Add an **AI clause to the consulting contract**: which tools, where, no training.
  - Consortium partners' content only with their consent.
- **Safeguards for production** (proposals contain confidential R&D information, IP and material under NDA):
  - only **approved model providers**, with a data processing agreement (DPA), **no training on inputs and limited or zero data retention**, EU hosting where possible;
  - **secure document storage with role-based access** per client project, and deletion after the project;
  - **source traceability and an audit log:** which source, which model version, who approved;
  - **no fabricated technical claims:** numbers and claims only with a source, checked in code;
  - **explicit human approval** before anything goes to the client or is submitted;
  - **POC and pilot only with public, synthetic or explicitly authorised project documents.**

---

## UC2 · Funding quick check for the website, as a lead magnet (rank 2)

### Problem
- Many SMEs do not know whether consulting is worth it, and they do not call.
- Others now try to apply themselves with free AI tools (see `sector_research.md` §3.4).
- Free matching tools already exist, so a plain "programme finder" adds nothing.

### Solution
1. **5–8 questions on the website:** what is planned, company size, location (Thuringia), timeline, rough budget, and whether the project has already started.
2. **A short personal result page:**
   - which *types* of funding could fit (e.g. state R&D grant, tax credit, EU demonstrator), with typical funding rates and the next deadline;
   - two or three things to prepare;
   - a clear note on the ZIM stop and what alternatives exist.
3. **The key step: "An experienced consultant will call you within 24 hours."** A booking link leads to the first meeting.

The tool opens the door; the consultant does the real assessment.

**Not in scope:** promising funding, final eligibility decisions, collecting confidential technical details on the website.

### Human in the loop
A consultant calls every lead. The AI never rejects anyone; unclear cases go to a human.

### Data
- **POC:** synthetic SME answers, plus public programme facts (guidelines, Förderdatenbank) with "valid from" dates.
- **Production:** form answers from website visitors.

### Value *(hypotheses to validate)*
- 2–4 qualified leads per month lead to about 1 additional contract per month. At an average fee of €8–10k that is ≈ **€100k per year**.
- A quick, polished result signals competence and sets the firm apart from free tools.
- It reaches SMEs who would otherwise "do it themselves with ChatGPT".

### Success criteria
- ≥ 30% of completed checks book a call.
- ≥ 25% of called leads become a first meeting.
- 0 factual errors on funding rates and deadlines in the test set. These facts come from a maintained table, not from the model.

### Competitors with similar AI applications
| Tool | What it does | Relevance |
|---|---|---|
| **FörderBase** | Free programme matching | Commodity |
| **Fördermittel KI-Agent** (Fördermittel-Vergleich.de) | Free AI agent for funding search, EU servers | Direct, free |
| **FördermittelNAVI** (DSK), **Förderlotse** | AI-supported search | Commodity |
| **Reflecta** | Matching, drafting, alerts as SaaS | Self-service rival |
| **Förderdatenbank des Bundes** | Official database with a search assistant | Free, official |
| Many consultancies | Classic web form "Fördercheck" without AI | Same idea, weaker |

**Our difference:** not breadth, but Thuringia depth, ZIM-stop alternatives, and **a real expert who calls back**.

### Why not just ChatGPT or Claude in the browser?
The SME *can* ask a chatbot, and many will. The quick check has to be **faster, verified and regional**: facts come from a maintained table with "valid from" dates, not from the model's memory, and there is a clear next step with a human. A chatbot cannot offer that.

### EU AI Act and GDPR
- **AI Act:**
  - Minimal risk.
  - **Transparency (Art. 50(1), applies from 08/2026):** if the check is conversational, users must be told they are interacting with AI.
  - Label the result as AI-generated and checked against our programme table.
  - Check for possible postponements of AI Act deadlines before go-live.
- **GDPR:**
  - Legal basis for the check: the user's request (Art. 6(1)(b)).
  - Privacy notice on the page.
  - Minimal questions, and a warning not to enter confidential details.
  - No automated decisions with legal effect (Art. 22): the AI never says "not fundable" as a final answer.
- **Marketing law:** follow-up e-mails to new leads need **prior consent** (§ 7 UWG, double opt-in).
- **Liability:** a disclaimer stating "no binding funding assessment".

---

## UC3 · Client campaigns: which existing clients fit a programme (rank 3)

### Problem
- Clients apply only 1–3 times a year. Between projects the relationship goes quiet, although existing clients are the most likely buyers: 69% of company projects go to firms with more than one project (own analysis of the Förderkatalog).
- When something changes in the market, the consultancy runs a campaign. Examples:
  - ZIM reopens in 2027;
  - a new Thüringen Verbund call;
  - the Forschungszulage for past projects;
  - a BIK call for decarbonisation;
  - a client's federal project ends in six months.
- **Today the target list is built by hand**: CRM exports, Excel filters and the memory of individual consultants. That takes days, and clients whose consultant has left are forgotten.
- Some fit is only visible in free text, such as project descriptions, past project titles and meeting notes. Filters on industry codes miss it.

### Solution
The **consultant defines the campaign** (programme or call). **The AI finds which clients fit and explains why.** It does not suggest programmes to the experts.

1. **Campaign brief:** the consultant selects the programme or call and sets key conditions. Example: "Thüringen Verbund call, SMEs in Thuringia, topic: photonics or hydrogen, deadline 03/2027."
2. **Hard rules in code:**
   - size (SME or not), location, legal form;
   - previous programmes used, end dates of running projects;
   - funding already received for the same topic;
   - no running project in the same programme.
3. **AI fit check on free text.** The AI reads the client's project descriptions, past project titles (incl. public Förderkatalog and CORDIS entries) and notes. For each client it gives a **short reason with the source**. Example: "Fits: 2024 ZIM project on laser welding (Förderkatalog FKZ …); topic matches call focus 'photonics'."
4. **Ranked list per consultant.** Each client is marked strong, possible or not suitable, with the reason. Each consultant sees their own clients.
5. **Draft of a personal e-mail per client**, referring to their own past project. The consultant edits and sends it, or calls instead.
6. **Campaign tracking:** contacted, interested, meeting, application. These results improve the next campaign.

**Reverse mode** for account reviews: before a client meeting, the consultant asks "which currently open calls could interest this client?" and gets a short list with deadlines. The consultant judges, the AI only gathers.

**Not in scope:** sending mails automatically, contacting clients who opted out, deciding which client is "worth it".

### Human in the loop
The consultant defines the campaign, checks the list, edits every mail and decides whom to contact. Clients with an opt-out are excluded by the rules before the AI sees them.

### Data
- **POC:** a **synthetic** CRM with about 50 fictional client companies (size, location, industry, past projects, free-text notes), plus public call texts and Förderkatalog data. The real Förderkatalog contains company names, so the POC uses fictional names.
- **Production:** the consultancy's CRM plus public project data on its own clients. CRM data quality is the main prerequisite and must be checked first.

### Value *(hypotheses to validate)*
- **Assumptions:** about 6 campaigns per year, each reaching ~40 well-fitting clients, of which 10% start a new project. That gives ≈ 24 projects × €10k average fee ≈ **€240k fee revenue per year**.
- About 2 days of list work saved per campaign ≈ 100 h per year.
- **No client is forgotten**, including clients of consultants who have left.
- **Timing:** when ZIM reopens or a call opens, the right clients are contacted in the first week.

### Success criteria
- ≥ 80% of "strong fit" clients are confirmed by the consultant (precision).
- Of 10 fitting clients planted in the synthetic CRM, ≥ 9 are found (recall).
- Every reason cites a real source; 0 invented project references.
- Response rate of campaign mails is higher than for the previous generic newsletter.

### Competitors with similar AI applications
| Tool | What it does | Relevance |
|---|---|---|
| **PNO Innovation Pulse** | Tailored client report on calls, partners and trends; €2,500/yr | Client-facing subscription, shows willingness to pay |
| **Wheesbee (PNO), Reflecta** | Alerts on new calls against a company profile | One company at a time, run by the client |
| **HubSpot Breeze, Salesforce Einstein** | Generic AI segmentation and e-mail drafts in a CRM | No funding logic, no programme rules |
| **Newsletters of consultancies and IHKs** | One message for everyone | What happens today |

**Our difference:** the screening runs on **the consultancy's own client base**, combines hard programme rules with free-text fit, and gives a sourced reason per client. The consultant keeps the relationship.

### Why not just ChatGPT or Claude in the browser?
- A chat cannot read 500 CRM records, apply programme rules reliably and return the same structure every campaign.
- Client data should not be copied into a consumer chat.
- This is a workflow on internal data, not a chat task.

### EU AI Act and GDPR
- **AI Act:** minimal risk, internal use, plus Art. 4 training.
- **GDPR:**
  - Client records contain personal data of contact persons.
  - Legal basis for using it for marketing: legitimate interest in existing customer relations (Art. 6(1)(f), recital 47).
  - **Right to object to direct marketing** (Art. 21): opt-outs are respected in the rules.
  - Data minimisation: only the fields needed for the fit check go to the model, never financials.
  - Use a business or API tier with a data processing agreement, EU region where possible.
- **Marketing law (§ 7 UWG):**
  - E-mails to existing clients without new consent are only allowed if all of these hold:
    - the address was obtained in connection with a sale;
    - the mail offers **similar own services**;
    - the client was told at collection that they can object, is reminded of it in every mail, and has not objected (§ 7(3) UWG).
  - Otherwise, consent is required.

### Optional extension (not recommended for now): searching new leads with addresses
**The idea:** find new companies outside the client base, for example Thuringian firms that recently received federal R&D funding (Förderkatalog) or match a call topic, enriched with address and contact data.

**Why we do not recommend it now:**
- **Cold e-mails to companies require prior consent** (§ 7(2) UWG). Cold B2B calls need at least presumed interest. A list of addresses cannot be used for mass outreach.
- Collecting named contact persons from websites or registers creates **information duties** (Art. 14 GDPR) and possible conflicts with the terms of use of the sources.
- Data quality and maintenance cost are high, and the benefit overlaps with UC2, which brings leads that contact the firm themselves.

**A lower-risk variant, if wanted later:** company-level signals only, with no personal data, shown to consultants as "worth a look". The consultant then decides on a lawful approach, such as events, partner networks or a phone call with presumed interest.

---

## 2. Compliance summary

| Question | UC1 Copilot | UC2 Quick check | UC3 Client campaigns |
|---|---|---|---|
| AI system (AI Act)? | yes | yes | yes |
| Prohibited practice? | no | no | no |
| High-risk (Annex III)? | no | no | no |
| Transparency duty (Art. 50)? | no (internal) | **yes**, if chatbot-like | no (internal); mails are written and sent by the consultant |
| AI literacy (Art. 4) | training | training | training |
| Personal data | CVs, staff names | contact data of leads | contact persons in CRM |
| Special legal points | trade secrets, NDAs, § 264 StGB | § 7 UWG consent, disclaimer | § 7(3) UWG, Art. 21 objection |
| Data class (see below) | 🔴 | 🟡 | 🟡 |

**Data classes, the rule of thumb for the whole firm:**
- 🟢 **Public** (guidelines, calls, Förderkatalog, tenders): any tool, including the browser chat.
- 🟡 **Internal or client data, normal** (contact data, project titles, notes): only approved business tools with a data processing agreement, no training on inputs, EU hosting where possible.
- 🔴 **Highly confidential** (unpublished technology, patents, financials, CVs, partner know-how): only in the approved environment, minimal, pseudonymised where possible, with client consent.

**General measures:**
- an AI clause in the consulting contract;
- a list of approved tools;
- Art. 4 training for all staff;
- a human approves every output that leaves the firm;
- a deletion policy for working copies.

We write "**prepared for**" GDPR and AI Act, not "fully compliant". A final check by a data protection officer and legal counsel is part of the rollout.

---

## 3. What this means for the POC and MVP

- **n8n PoC (built, slim version): the ZIM application copilot, UC1.**
  - **8 nodes:** form → ZIM knowledge base → AI 1 analyst & gap analysis → AI 2 writer → AI 3 reviewer → AI 4 editor → code evidence check → result page (screenshot `n8n/screenshot_workflow.png`).
  - **Input:** meeting notes, master data and an optional outline.
  - **Output:** a first draft of the **application package a–e** (guideline 6.1.1).
    - a) checklist of documents + incentive effect;
    - b) project content in 5 sections;
    - c) not applicable;
    - d) staff and costs: the AI reads off, the code calculates;
    - e) market launch concept with target criteria.

    Every statement shows its source and verbatim quote, the reviewer's objections sit at the passage, and the prioritised questions say who can answer them.
  - **Funding knowledge and project knowledge are kept apart.**
  - **The code checks** verbatim quotes, numbers only with evidence, and the "we" form. It also calculates the costing and checks the checklist of documents.
  - **Acceptance test "nothing invented"** (camera false alarms) passed on the real AI output.
  - Details: [n8n/workflow_documentation.md](../n8n/workflow_documentation.md). Result page of the demo run: `n8n/demo/ergebnis.html`.
- **LangSmith:** a trace per run (editor → reviewer); metrics measured by code. See [langsmith/README.md](../langsmith/README.md).
- **MVP (Round 2), "one capability end to end":**
  - Second round with the reviser (before/after, accept or reject).
  - An interactive view. A full version already exists as a prototype in `archive/poc_v2_vollversion`.
  - Match the outline to the official FZD field structure.
  - Read in the FAQ and the application notes.
  - Build a desk-research package per case for the state of the art.
  - Add a consistency check across budget, work packages and milestones.
  - Several dossiers with an answer key; time measurement and a blind expert comparison (central hypothesis 6 → 1 consultant day).
  - Then LIFE SAP as the second programme.
- **Alternative if Round 1 feedback prefers a smaller POC:** UC3 with a synthetic CRM. The planted fitting clients make precision and recall easy to test.

---

## Sources

- **ZIM stop:** [BTU Transfer](https://www.b-tu.de/transfer/aktuelles/ansicht/31904-zim-befristeter-antragsstopp-seit-dem-7-juli-2026), [IHK Dresden](https://www.ihk.de/dresden/servicenavigation/presse-publikationen/meldungen/antragsstopp-zim-7111058), [hib 695/2026](https://www.bundestag.de/presse/hib/kurzmeldungen-1211022), [DIHK](https://www.dihk.de/de/newsroom/antragsstopp-verunsichert-betriebe-183744)
- **AI-generated proposals, blind expert comparison:** Blege, A. (2026), *Can AI Close the Grant Funding Gap?*, SSRN preprint, [doi:10.2139/ssrn.7264680](https://doi.org/10.2139/ssrn.7264680)
- **AI in EU proposals:** [JRC study](https://publications.jrc.ec.europa.eu/repository/handle/JRC146131), [RVO: AI in proposals](https://english.rvo.nl/topics/horizon-europe/how-use-ai-grant-proposal-writing), [EMDESK guide](https://www.emdesk.com/horizon-2020-horizon-europe-basics-guide/horizon-europe-using-ai-in-grant-proposal-writing-responsibly), [EUACC guide](https://www.euacc.ai/guides/ai-grant-writing)
- **Proposal and matching tools:** [GrantBite: AI application software 2026](https://www.grantbite.com/de/blog/10-beste-ki-antragssoftware-2026), [OMR: Fördermittel KI-Agent](https://omr.com/de/reviews/product/foerdermittel-ki-agent), [KI-Syndikat FörderNavi](https://www.ki-syndikat.de/tools/foerdernavi/), [b2match / WinGrants](https://www.b2match.com/e/eu-clean-industrial-deal-brokerage/opportunities/UGFydGljaXBhdGlvbk9wcG9ydHVuaXR5OjIzOTMwMQ==). Further tools, incl. PNO Innovation Pulse and Reflecta, are listed in `sector_research.md` §6.3 and `opportunities_risks.md`.
- **Own analysis:** repeat recipients and project end dates from the Förderkatalog (`research/data_analysis.md`).
- **Legal framework (to be checked by counsel):** EU AI Act (Regulation (EU) 2024/1689) Art. 4, 5, 50, Annex III; GDPR Art. 5, 6, 13, 14, 21, 22, 28; recital 47 GDPR; § 264 StGB; § 7 UWG; GeschGehG
