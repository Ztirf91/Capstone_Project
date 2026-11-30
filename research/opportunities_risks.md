# Opportunities, Risks and AI Use Cases — Innovation & Funding Consultancy

> **Client profile (Round 1 scenario).** Chleo is CEO of a ~100-person innovation and funding consultancy in Germany (medium-sized). The profile is modelled on the **public** profile of EurA AG as an example of the segment. No internal company data is used. Every number below is either cited or marked *estimate*/*hypothesis*. Interviews with practitioners (planned) will confirm or reject the hypotheses.

## 1. Business context

| Dimension | Profile (assumption unless cited) |
|---|---|
| Service | Identify suitable public funding (state, federal, EU) for R&D and innovation projects, incl. the R&D tax credit (Forschungszulage); write applications; manage funded projects |
| Clients | Mainly SMEs and the Mittelstand, plus research partners in consortia |
| Programmes | e.g. ZIM, Forschungszulage, KMU-innovativ, FTI-Thüringen, Horizon Europe, EIC Accelerator, Eurostars, LIFE SAP, Innovation Fund (full list: `sector_research.md` §4) |
| Revenue model | *Hypothesis:* mix of success fees (share of approved grant) and fixed fees |
| Scarce resource | Senior consultant time (programme knowledge + writing + client trust) |
| Size implication | Medium: some processes and budget, maybe one IT person. → Small tools on top of email, documents and CRM. No large IT project. |

### Value chain

```
1 Market &     2 Lead          3 Qualification  4 Offer &     5 Application   6 Submission   7 Project      8 Reporting /
  call watch  →  generation  →   & matching   →   contract  →   writing     →   & formal   →   management →   final proof
                                                                                  checks                        of use
```

## 2. Method

1. **Map pain points** along the value chain (hypotheses H1–H5, to be validated in interviews).
2. **Find AI opportunities** for each step. Rule from the bootcamp: hard rules go into deterministic code, the LLM only does language, semantic matching and drafting (*prediction*). The consultant keeps *judgment* (Agrawal/Gans/Goldfarb).
3. **Score** each opportunity: Impact (1–5) × Feasibility (1–5) as a High-Impact/Low-Effort matrix. Add the EU AI Act tier and the human-oversight level.
4. **Bottleneck test** (Theory of Constraints): only an opportunity that hits the bottleneck raises throughput.
5. **Risk map**: likelihood × impact, with mitigation and owner.

## 3. Opportunity map

| # | Step | Pain (hypothesis) | AI opportunity | Value lever | Data | Impact | Feasib. | AI Act tier | Human role |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 1 Call watch | Many portals and constant changes. Relevant calls are found late or missed (H3) | **Call & tender radar**: monitor feeds/APIs, match to client profiles, alert with reasoning + deadline | Upsell to existing clients; no missed deadlines | EU Funding & Tenders portal, TED API, federal announcements | 4 | **5** | Minimal | Consultant decides whether to contact the client |
| O2 | 2 Leads | Cold acquisition is expensive | **Follow-on lead finder**: companies whose funded project ends soon are warm leads | Cheaper acquisition, better conversion | Förderkatalog des Bundes (project end dates), CORDIS | 4 | 4 | Minimal | Consultant decides on outreach (UWG: no automated cold email) |
| O3 | 2 Leads / 3 Qualification | SMEs do not know whether consulting is worth it and do not call; others try free AI tools. Hours go into leads that later fail hard criteria (H1) | **Funding quick check on the website (lead magnet)**: 5–8 questions → funding types, typical rates, next deadline; hard criteria (SME status, location, project not started) checked **by code**; always ends with "an experienced consultant will call you". *Not* a programme recommender for consultants: they know the top programmes already | New qualified leads; fewer dead leads | Programme guidelines (Förderdatenbank, Bundesanzeiger), EU SME definition | **5** | 4 | Limited (Art. 50 transparency if conversational) | Consultant calls every lead |
| O4 | 4 Offer | Fee quotes are hand-made | Offer draft from the matched programme + effort template | Speed | Internal templates (*not public → synthetic*) | 2 | 4 | Minimal | Consultant sets price |
| O5 | 5 Writing | Writing is the biggest time block (*estimate: 40–80 h per application*). It limits how many applications a consultant can handle and makes small projects unprofitable (H2) | **Application copilot**: client project brief + programme template → section-by-section draft mapped to the evaluation criteria, gaps turned into client questions, every claim not in the brief **flagged** | Capacity +; **fixed-price offers for small projects = new segment** | Public templates/guidelines (e.g. ZIM, Horizon Part B), synthetic briefs | **5** | 3 | Minimal | Consultant writes the final version and confirms every fact |
| O6 | 6 Formal check | Applications are rejected over missing annexes or formal errors | Completeness checklist against programme requirements | Fewer formal rejections | Guidelines | 3 | **5** | Minimal | Consultant signs off |
| O7 | 7 Project mgmt | Change requests and deadlines across many projects | Deadline/milestone tracker from grant notices | Fewer missed obligations | Grant notices (*synthetic*) | 3 | 4 | Minimal | Project manager |
| O8 | 8 Reporting | Interim reports and final proof of use bind capacity after approval | Report draft from milestones + cost data | Recurring revenue becomes profitable | Synthetic project data | 3 | 3 | Minimal | Consultant |
| O9 | Cross-cutting | Programme knowledge sits in senior heads; onboarding is slow | **Internal programme Q&A** (RAG with citations) for juniors | Faster onboarding; less dependence on seniors | Guidelines | 3 | 4 | Minimal | Senior reviews |
| O10 | 5 Writing (start) | Writers re-read long call documents again and again; requirements get missed | **Call document intelligence + requirements matrix**: ingest all call documents, answer questions with citations, list every requirement and show where the draft covers it *(inspired by JMJW / Maybe\*)* | Fewer missed requirements; faster start | Call texts, guidelines | 4 | **5** | Minimal | Consultant checks the matrix |
| O11 | 3 Qualification / 5 Writing | Unclear what a funder actually funds in a topic | **"What gets funded" research**: similar funded projects, typical grant size, duration, funding body → positioning arguments *(inspired by JMJW buyer research)* | Better-targeted applications | Förderkatalog, CORDIS | 3 | 4 | Minimal | Consultant |
| O12 | 5 Writing / consortia | The state-of-the-art section and the search for consortium partners take days | **State-of-the-art & partner scouting**: patents, papers and funded projects → draft prior-art paragraph + partner shortlist with reasons *(inspired by Wheesbee)* | Faster sections; stronger consortia | OpenAlex, PatentsView/EPO, CORDIS | 4 | 3 | Minimal (GDPR: researcher names from public profiles only) | Consultant contacts partners |
| O13 | Between projects | Clients apply only 1–3 times a year, so the relationship goes quiet | **Client "Funding & Innovation Pulse"**: recurring tailored report with new calls, partner opportunities and funding trends for the client's technology; consultant verifies before sending *(inspired by PNO Innovation Pulse, listed at €2,500/year)* | **Recurring revenue** + retention + upsell trigger | Call data + CORDIS + Förderkatalog (cf. UC3) | 4 | 4 | Minimal | Consultant reviews each report |
| O14 | Whole chain | SMEs with small projects cannot afford full consulting | **Expert-backed self-service platform**: SMEs run match + first draft themselves and escalate to a consultant when needed *(inspired by Grantific: Catalyze + Brainial)* | New segment; lead funnel into consulting | All of the above | 5 | 2 | Limited (Art. 50 transparency: users interact with AI) | Consultant on escalation |
| O16 | Between projects / 2 Leads | When a programme opens or changes (ZIM reopening, new state call), target lists of existing clients are built by hand from CRM exports and memory; fit hidden in free text is missed; clients of departed consultants are forgotten | **Client campaign screening**: the consultant defines the campaign (programme/call); rules in code filter the client base (size, location, project end dates, programmes used, opt-outs); the LLM checks free-text fit and gives a sourced reason per client; draft mail per client | Follow-on projects from the existing base (69% of company projects go to repeat recipients) | CRM (*synthetic* in POC), Förderkatalog, CORDIS, call texts | 4 | 4 | Minimal | Consultant checks the list, edits and sends every mail (§ 7(3) UWG) |
| O15 | 5 Writing (consortia) | Multi-partner applications: inconsistent numbers, names, work packages across partner inputs | **Consortium workspace with consistency checks** (budget totals, partner names, WP numbering by code; LLM flags contradictions) *(inspired by Grantific collaboration workspace)* | Fewer formal errors in EU applications | Synthetic proposals | 3 | 3 | Minimal | Coordinator |

### Prioritisation

```
            Feasibility →     2        3            4               5
Impact   ┌────────────────────────────────────────────────────────────┐
  5      │                   O14      O5 copilot   O3 quick check      │  ← core / strategic
  4      │                            O12          O2 O13 O16 campaigns│  O1 radar  O10 matrix  ← quick wins
  3      │                            O8  O15      O7 O9 O11           │  O6
  2      │                                         O4                  │
         └────────────────────────────────────────────────────────────┘
```

**Selected use cases for Round 1** (full detail in `use_cases.md`, ranked by expected benefit):
1. **UC1: Application copilot for LIFE SAP and ZIM** (O5 + O10 + O11). It attacks the largest time block (H2) and makes cheaper packages possible. A large LIFE proposal is quoted at about €36–40k plus success fee in practice, which many SMEs decline. While ZIM is stopped (since 07.07.2026, reopening aimed for early 2027), it lets the team prepare a backlog of near-ready drafts. **n8n POC and MVP core**: requirements matrix from the call with citations, gap list, section drafts from given facts only, consistency checks in code.
2. **UC2: Funding quick check on the website as a lead magnet** (O3). It brings new leads; every lead gets a call from an experienced consultant.
3. **UC3: Client campaigns** (O16, building on O2 and O13). The consultant chooses the programme, and the AI finds which existing clients fit and why.

**Design principle (from practitioner feedback):** the consultants have up to 20 years of experience. Showing them "the top 3 programmes" would add nothing, and they would spot its errors. So the AI takes the tedious work (reading calls, checking consistency, screening lists, drafting), and programme suggestions go to SMEs only as a door-opener.

**Considered but not selected for Round 1:**
- **O1 call & tender radar.** Relevant tenders for writing or coordinating funding applications are rare: about 10–15 per year in Germany (own analysis of TED and oeffentlichevergabe.de, 11/2026). New calls are covered inside UC3 campaigns.
- **First-meeting transcript app.** Its value is real (protocol and standard form from the meeting transcript), but it was deprioritised by the user. It remains a roadmap option.
- **Weekly team briefing.** Low cost, but the smaller value.
- **New-lead search with addresses.** Cold e-mails need prior consent (§ 7(2) UWG), and named contacts trigger information duties (Art. 14 GDPR). It is only listed as an optional extension of UC3.

**Roadmap / Round 2 candidates:**
- **O13 Pulse report** as a client-facing, recurring version of UC3. There is a public price anchor of €2,500/year.
- **O12 state-of-the-art & partner scouting** as an extension of UC1.
- **O14 expert-backed self-service** as the commercialisation path, growing out of UC2 (Round 2 strategic plan).
- **O15 consortium workspace** only if EU projects become the focus.

*Bottleneck caveat:* UC2 and UC3 create more demand. They only pay off if writing capacity keeps up, which is why UC1 comes first. If interviews show that acquisition, not writing, is the bottleneck (H2 rejected), UC3 moves up.

### Market scan: what comparable players already do (pages read 26.11.2026)

| Player | What it is | Functions | Pricing / numbers (self-reported) | Lesson for us |
|---|---|---|---|---|
| **Grantific** (Catalyze Group + Brainial, NL, launched 31.03.2026) | Joint venture of a grant consultancy and an AI tender platform | AI proposal development, research assistant, shared workspace, consultants inside the platform; matching and partner matchmaking "coming soon" (site read 27.11.2026) | No pricing. "Save over 60% of time"; Catalyze: >€2bn secured for clients; Brainial: 70,000+ tenders | **Consultancy + AI vendor partnership** is a real model (build vs. buy vs. partner). "Expert-backed" is the selling point, not the AI. |
| **Wheesbee** (PNO Innovation) | Technology-intelligence SaaS | Tech/trend insights, technology scouting, competitor benchmarking, partner finding, funding access, portfolio management | Demo only. Claims +700 funding opportunities, +2m funded projects, +440m patents/papers | Funding sits inside a broader **innovation-intelligence** offer, so data on patents, papers and projects is part of the value. |
| **Innovation Pulse** (PNO Innovation) | Subscription report | Collaboration opportunities, open innovation, funding programmes, tech insights, benchmarking; reports + monthly updates; consultant tailors at onboarding | **€2,500 / year** | A productised, **recurring** offer exists and has a price anchor. |
| **Reflecta Fördermittelkompass** (Reflecta gGmbH, Berlin, non-profit; publicly co-funded) | AI funding search + application helper for **Germany**, Austria, EU | Search profile → AI matching ("recommended / partly / not fitting") → AI-guided application drafting; email alerts for new calls; client management for consultants ("Navigator") | **>13,000 programmes** (≈600 EU); updated automatically several times a week. **€75–285/month** (€750–2,850/year); non-profit discounts. Hosting in Germany, no training on project data. Claims "70% time saved", "40% higher approval rate" (FAQ: no statistics collected) | **Basic matching + drafting is already a cheap commodity in Germany.** It still lists go-inno as "ongoing" although the ministry ended it → **breadth without verification**. Directly addresses consultants → **buy vs. build** becomes a real question for Chleo. |
| **JMJW Consulting** on Maybe\* (UK, vendor case study) | Bid and grant-writing consultancy using AI agents | Document intelligence over tender documents, automated buyer research (council sites, board minutes), stage-based bid agents | **32–40 h saved of ~160 h per proposal (20–25%)**; "77% success rate" on 9 bids; data isolated per client, not used for training | The most realistic **savings anchor**. Humans keep strategy and quality, agents do research and first drafts. |

**Takeaways**
1. **The market is validated**: established consultancies are already investing. That is evidence of demand, and of competition.
2. **"Human expert + traceable outputs" is now table stakes.** All players claim it, but none explains *how* transparency is verified. Our differentiator is **verifiable transparency**: citations checked by code, every call traced in LangSmith, explicit out-of-scope list.
3. **Recalibrate the business case.** The only concrete external figure is **20–25% time saved** per proposal (vendor-reported). Use that as the **base case**, and treat larger savings (our earlier estimate) only as the upside scenario in the sensitivity analysis.
4. **The gap is depth, not coverage.** Reflecta shows that German programme coverage, matching, drafting and alerts already exist as a ~€1,000–3,000/year SaaS. Competing on breadth is pointless. What a SaaS cannot have is **the consultancy's own expertise**: its successful past applications, evaluator feedback, programme-specific writing patterns and judgment on R&D-heavy programmes (ZIM, KMU-innovativ, EIC). Glasbox encodes *that*, with **verified** citations and validity dates, the opposite of "13,000 programmes, some outdated".
   **Build vs. buy for Chleo:** buy a SaaS for broad search (cheap, good enough); build Glasbox only for the core value (R&D application quality + proprietary know-how + verifiable transparency). This makes the business case smaller but more honest.
5. **Recurring revenue** (Pulse-type reports) solves the main weakness of the consulting model: clients apply rarely.

## 4. Deliberately out of scope

| Excluded | Why |
|---|---|
| Automatic submission of applications | Liability for facts stays with applicant and consultant |
| "Approval probability" score | Pseudo-precision; could steer decisions about founders/sole traders (natural persons) |
| Monitoring or ranking consultants' performance with AI | Workplace surveillance; emotion recognition at work is prohibited (AI Act Art. 5) |
| Automated cold emailing of leads; mass outreach from scraped address lists | Prior consent needed for e-mail advertising (§ 7(2) UWG); information duties for collected contacts (Art. 14 GDPR) |
| Sending campaign mails without consultant review | Existing-client mails are only allowed under § 7(3) UWG; opt-outs (Art. 21 GDPR) must be respected |
| Training models on client project ideas | Trade secrets; client trust |

Stating what the AI must **not** do is part of the transparency answer to Chleo.

## 5. Risk map

Scale: Likelihood (L) and Impact (I) 1–3; score = L × I.

| # | Area | Risk | L | I | Score | Mitigation | Owner |
|---|---|---|---|---|---|---|---|
| R1 | Regulatory / legal | **Invented facts** in an application. False statements in grant applications can be criminal (subsidy fraud, § 264 StGB) | 2 | 3 | **6** | Copilot uses only facts from the client brief; every other claim is flagged; consultant confirms each fact; a code check verifies that every citation exists word for word in the source | Consultant + tech lead |
| R2 | Regulatory / legal | **Confidentiality**: client project ideas are trade secrets; transfer to a US LLM provider | 2 | 3 | **6** | EU region / EU provider option, DPA, no training on data, data minimisation, retention limits | DPO |
| R3 | Regulatory | **Funder rules on AI use** in applications are unclear or change | 2 | 2 | 4 | Check per programme; disclosure policy; applicant stays responsible | Compliance |
| R4 | Technical | **Outdated guidelines**: programme changed or closed, AI cites an old version | 3 | 2 | **6** | Every document carries a validity date; weekly update job; "valid as of" shown in every answer | Knowledge owner |
| R5 | Technical | LLM provider outage, cost spike with long guidelines | 2 | 2 | 4 | Fallback provider, prompt caching, token tracking in LangSmith, budget alerts | Tech lead |
| R6 | Ethical | **Screening bias** (UC2, UC3): the system favours "typical" clients (tech-heavy, urban, well-documented in the CRM) and overlooks others | 2 | 2 | 4 | Coverage test with diverse synthetic profiles; consultant reviews "not suitable" cases; recall test with planted fitting clients | Team lead |
| R7 | Ethical / quality | **Homogenised applications**: many AI-written texts look alike and evaluators lose trust | 2 | 2 | 4 | AI drafts structure and gaps; the innovation story is written by humans; style guide | Consultant |
| R8 | Operational | **Automation bias**: consultants stop checking drafts | 2 | 3 | **6** | Mandatory fact confirmation, random second review, AI-literacy training (AI Act Art. 4) | Team lead |
| R9 | Operational | **Staff acceptance**: fear of replacement | 2 | 2 | 4 | Frame as relief from routine work; involve consultants in the pilot; measure time saved, not headcount | CEO |
| R10 | Strategic | **Disintermediation**: direct-to-SME AI tools make basic matching a commodity | 2 | 3 | **6** | Move the value proposition to judgment, application quality and success rate; use a public "quick check" as lead magnet | CEO |
| R11 | Strategic | **Fee model pressure**: faster work erodes hourly or success-fee logic | 2 | 2 | 4 | Fixed-price packages for small projects; reinvest capacity into volume | CEO |
| R12 | Strategic | **Cheap SaaS and consultancy-backed platforms** already cover matching and drafting (Reflecta in Germany at €75–285/month; Grantific, PNO's Wheesbee internationally); SMEs may skip the consultant for simple programmes | 3 | 3 | **9** | Do not compete on breadth: buy/partner for search, build only the proprietary-expertise layer (R&D applications, past-application knowledge, verified citations); focus on complex, high-value programmes | CEO |
| R14 | Operational | **Expert rejection**: experienced consultants see outputs that state the obvious (e.g. "top 3 programmes") or contain errors and stop using the tools | 2 | 3 | **6** | Design for experts: AI does tedious work only, shows sources, never recommends programmes to consultants; consultants co-design the pilot | Project lead |
| R15 | Regulatory / legal | **Marketing law in campaigns** (UC2, UC3): mails without valid consent or outside the § 7(3) UWG exception | 2 | 2 | 4 | Opt-out and consent fields as hard filters in code; consultant sends every mail; double opt-in on the website | Marketing + DPO |
| R13 | Business case | **Overestimated savings**: real time saved is closer to 20–25% (external anchor) than to our upside estimate | 3 | 2 | **6** | Base case uses 20–25%; pilot measures real hours per application before rollout | Project lead |

**Top risks (score ≥ 6):** R1, R2, R4, R8, R10, R12, R13, R14. These drive the design: citations + code check, EU hosting, versioned guidelines, mandatory human sign-off, and a strategy that sells judgment instead of search.

## 6. Answer to "AI is a black box"

1. **Every recommendation shows its source**: the exact passage of the guideline.
2. **The AI does not grade itself**: deterministic code checks hard criteria and citations.
3. **Every call is traceable** in LangSmith: input, output, time, cost per case.
4. **Clear limits**: no submission, no approval score, no training on client data.
5. **The human decides**: the consultant signs off every fact and every client contact.

## 7. Hypotheses to validate (practitioner interviews)

| ID | Hypothesis | Supports | Rejected if… |
|---|---|---|---|
| H1 | Many first-contact leads never become an application, mainly because of hard criteria | UC2 | Leads mainly fail on budget/timing, not eligibility |
| H2 | Writing is the largest time block and limits capacity | UC1 | Writing is fast; the bottleneck is client data collection or acquisition |
| H3 | Campaign target lists for existing clients are built by hand and miss fitting clients | UC3 | The CRM already segments well; lists take hours, not days |
| H4 | Small projects and large LIFE proposals are turned down or lost because of price | UC1 business case | Clients accept current fees; small projects are already profitable |
| H5 | Confidentiality is the main adoption barrier, not accuracy | R2 priority | Accuracy concerns dominate |
| H6 | SMEs use a website quick check and accept a callback | UC2 | Visitors leave without booking; they prefer free tools |
| H7 | CRM data is good enough for screening (project descriptions, end dates, opt-outs) | UC3 | Key fields are missing or outdated |
| H8 | **Pilot hypothesis:** with the copilot, the total human effort for a ZIM proposal falls from about 6 consultant days to 1 at equal quality (evidence on AI drafting speed vs. expert quality: Blege 2026, `data_analysis.md` §2.8) | UC1 business case | Time logs show > 1.5 days, or blind expert scores are clearly below conventional proposals |

---
*Market scan sources (accessed 26.11.2026, self-reported vendor claims, not independently verified):* [Grantific launch (Catalyze Group)](https://www.catalyze-group.com/catalyze-group-and-brainial-launch-new-strategic-venture-grantific-an-expert-backed-ai-powered-grant-writing-platform/) · [Wheesbee (PNO Innovation)](https://www.wheesbee.eu/) · [Innovation Pulse (PNO Innovation)](https://pno.innovation-pulse.com/) · [JMJW case study (Maybe\*)](https://www.maybetech.com/case-studies/jmjw) · [Reflecta Fördermittelkompass](https://foerdermittelkompass.reflecta.org/)

*Sources and data:* Förderkatalog des Bundes, Förderdatenbank des Bundes, CORDIS, TED / EU Funding & Tenders portal (access and licences to be confirmed in `sector_research.md`). Figures marked *estimate* are assumptions for the Round 1 conversation, not client data. Legal points are a compliance-preparation view, not legal advice.
