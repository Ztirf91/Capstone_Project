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
| **1** | **Application copilot (LIFE SAP + ZIM)** | Proposal writers | Largest time block in the business; cheaper packages open new segments | ≈ 3,300 h ≈ **€250k** time + new LIFE clients | Medium–high | **Yes**, several (Grantific, Proposia, WinGrants.ai, GrantBite, Reflecta) – none with an expert review layer for these two programmes |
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
- **ZIM** (the federal SME innovation programme) is the opposite: standardised, high volume, smaller amounts.
  - Since **07.07.2026 new ZIM applications are stopped**. The ministry aims to reopen in **early 2027**, depending on the 2027 budget. International ZIM calls are exempt ([BTU](https://www.b-tu.de/transfer/aktuelles/ansicht/31904-zim-befristeter-antragsstopp-seit-dem-7-juli-2026), [IHK Dresden](https://www.ihk.de/dresden/servicenavigation/presse-publikationen/meldungen/antragsstopp-zim-7111058)).
  - **When ZIM reopens, the first ones ready will be served first.** A copilot lets the team prepare a backlog of near-ready ZIM drafts now.
- Experienced writers spend much of their time on **tedious, repetitive parts**: reading the call, checking requirements, keeping budget, work packages and timeline consistent, formatting, page limits.

### Solution
The copilot does the tedious parts. The writer does the story and strategy.

1. **Requirements matrix from the call.** The AI reads the call text, the guide for applicants and the award criteria. It lists every mandatory section, criterion, indicator and page limit, each with a citation to the document.
2. **Gap list against the project profile** (the information collected in the first meetings). Example: "Missing for LIFE: baseline values for KPI X, letters of support, replication plan."
3. **Section drafts only from given facts.** Missing facts are marked `[OPEN: …]`, never invented.
4. **Consistency check (rules in code, not AI):** budget totals, person-months per work package vs. timeline, co-financing rate, page limits.
5. **Evaluator check.** The AI scores the draft against the *published* award criteria and points to weak passages, naming the criterion each one refers to.
6. **Similar funded projects as evidence** for state of the art and novelty. Sources are public: the LIFE project database, CORDIS and the Förderkatalog.

**Not in scope:** submitting, choosing the programme, writing the innovation story without the writer, generating numbers.

### Human in the loop
The writer chooses the programme and the story, edits every draft and signs off. The client confirms all facts. **The applicant is liable for every statement**: false statements can be subsidy fraud (§ 264 StGB).

### Data
- **POC:** public call documents (LIFE call texts, ZIM guideline) plus **synthetic** project profiles. No real client data.
- **Production:** client documents in an approved environment (see compliance).
  - Past applications belong to the clients. They can be used as examples only with consent or anonymised.
  - Own templates, checklists and evaluator feedback can be used freely.

### Value *(hypotheses to validate)*
- **Assumptions:** about 120 ZIM-type applications at 60 h each and about 15 large EU applications at 250 h each per year. **30% time saved.**
  - The best public anchor: a UK bid consultancy using AI agents saved **20–25% of ~160 h** per proposal (vendor case study, see `opportunities_risks.md`).
- **Result:** ≈ 2,160 h + 1,125 h ≈ **3,300 h ≈ €250k per year**, or about 2 FTE of capacity.
- **New segment:** a LIFE package at roughly €12–15k plus success fee becomes viable for clients who decline €36–40k.
- **ZIM reopening:** with a ready backlog, the consultancy is among the first to submit once the stop is lifted.

### Success criteria
- The requirements matrix covers ≥ 95% of mandatory items (checked against a manual list).
- 0 invented facts in drafts: every number is traceable to the profile or marked `[OPEN]`.
- Writers rate ≥ 70% of drafts as "small edits needed".
- Time per ZIM draft −30%.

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

- **Proposed n8n POC: UC1, stage 1, for LIFE SAP.** It is the core of the MVP and has the clearest value story.
  1. **Trigger:** a new row in a Google Sheet with a synthetic project profile.
  2. **AI node:** builds the requirements matrix from the public call text and award criteria, with citations.
  3. **AI node:** produces a gap list plus one section draft, using only the facts given and marking gaps `[OPEN]`.
  4. **Output:** back to the sheet, and by e-mail to the writer.
- **LangSmith sample:** 10 synthetic profiles. It measures the share of mandatory requirements found, the number of invented facts, and the gaps detected. Test cases are kept separate from the cases used to tune the prompt.
- **MVP (Round 2), "one capability end to end":** profile → requirements matrix → gap list → section drafts → consistency check, for LIFE SAP, then ZIM as the second programme. UC2 and UC3 follow later.
- **Alternative if Round 1 feedback prefers a smaller POC:** UC3 with a synthetic CRM. The planted fitting clients make precision and recall easy to test.

---

## Sources

- **ZIM stop:** [BTU Transfer](https://www.b-tu.de/transfer/aktuelles/ansicht/31904-zim-befristeter-antragsstopp-seit-dem-7-juli-2026), [IHK Dresden](https://www.ihk.de/dresden/servicenavigation/presse-publikationen/meldungen/antragsstopp-zim-7111058), [hib 695/2026](https://www.bundestag.de/presse/hib/kurzmeldungen-1211022), [DIHK](https://www.dihk.de/de/newsroom/antragsstopp-verunsichert-betriebe-183744)
- **AI in EU proposals:** [JRC study](https://publications.jrc.ec.europa.eu/repository/handle/JRC146131), [RVO: AI in proposals](https://english.rvo.nl/topics/horizon-europe/how-use-ai-grant-proposal-writing), [EMDESK guide](https://www.emdesk.com/horizon-2020-horizon-europe-basics-guide/horizon-europe-using-ai-in-grant-proposal-writing-responsibly), [EUACC guide](https://www.euacc.ai/guides/ai-grant-writing)
- **Proposal and matching tools:** [GrantBite: AI application software 2026](https://www.grantbite.com/de/blog/10-beste-ki-antragssoftware-2026), [OMR: Fördermittel KI-Agent](https://omr.com/de/reviews/product/foerdermittel-ki-agent), [KI-Syndikat FörderNavi](https://www.ki-syndikat.de/tools/foerdernavi/), [b2match / WinGrants](https://www.b2match.com/e/eu-clean-industrial-deal-brokerage/opportunities/UGFydGljaXBhdGlvbk9wcG9ydHVuaXR5OjIzOTMwMQ==). Further tools, incl. PNO Innovation Pulse and Reflecta, are listed in `sector_research.md` §6.3 and `opportunities_risks.md`.
- **Own analysis:** repeat recipients and project end dates from the Förderkatalog (`research/data_analysis.md`).
- **Legal framework (to be checked by counsel):** EU AI Act (Regulation (EU) 2024/1689) Art. 4, 5, 50, Annex III; GDPR Art. 5, 6, 13, 14, 21, 22, 28; recital 47 GDPR; § 264 StGB; § 7 UWG; GeschGehG
