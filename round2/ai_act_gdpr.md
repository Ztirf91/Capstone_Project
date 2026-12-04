# EU AI Act and GDPR: ZIM application copilot (UC1)

*Glasbox – Round 2. Revised 04.12.2026 for the pilot in the Erfurt branch (one consultant and a deputy) and for the current state of the app. Legal status re-checked on 04.12.2026, including the AI Omnibus (Regulation (EU) 2026/1744, in force since 27.07.2026). This is a structured assessment by a consultant, not legal advice. We say **"prepared for"** the AI Act and GDPR, not "compliant". A data protection officer and legal counsel sign off before real client data is used.*

## 1. EU AI Act, step by step

| Step | Question | Answer for the copilot | Why |
|---|---|---|---|
| 1 | Is it an AI system? | **Yes** | LLM-based agents generate text and assessments from inputs (Art. 3(1)) |
| 2 | Which role do we have? | **Deployer** (the consultancy). OpenAI is the provider of the general-purpose model | The consultancy uses the system under its own authority. GPAI obligations sit with the model provider |
| 3 | Prohibited practice (Art. 5)? | **No** | No manipulation, social scoring, biometric use or similar. The two practices the Omnibus added to Art. 5 (e.g. non-consensual intimate content) do not apply |
| 4 | High-risk (Annex III)? | **No** | Writing an application for a client is not listed. The nearest item, Annex III 5(a), covers **public authorities** deciding on public benefits. The copilot does not decide on funding, staff or creditworthiness. It describes the qualification of the client's project staff for the application; it does not assess people for employment decisions (Annex III 4) |
| 5 | Transparency duty (Art. 50)? | **No direct duty** | Art. 50 applies since 02.08.2026 and was not postponed by the Omnibus. The copilot is an internal tool, no chatbot facing the public (Art. 50(1)). An application goes to the funding body and is not published to inform the public (Art. 50(4)); it is reviewed and signed off by a human. Charts in the application are drawn by code or taken from cited sources, not AI-generated images |
| 6 | AI literacy (Art. 4)? | **Yes** | Since the AI Omnibus, deployers must take measures that **support** AI literacy of the staff who use the system. A guaranteed "sufficient level" is no longer required, but the duty stays |
| **Result** | | **Minimal risk + Art. 4 measures** | |

**What we do for Art. 4:** a 2-hour training for the Erfurt consultant and the deputy before the pilot (how the agents work, where they fail, Gates A–D, data classes), a one-page "rules of use", and an attendance record. Anyone who joins later gets the same training first.

**Boundaries that keep it minimal risk (out of scope on purpose):**
- no automated decision on which client or project gets an application;
- no scoring of client staff (CVs are only placed in the document);
- no submission to the funding portal and no message to a client without a consultant. The app drafts questions and reminder mails; the consultant copies and sends them;
- personnel planning (who works how many months in which work package) is a proposal that the consultant agrees with the client. The app does not rate staff.

**Funder rules on AI use:** the applicant stays fully responsible for every statement. Some funders ask about AI use, and Horizon Europe requires a disclosure in the application form. For ZIM no disclosure rule is known to us. This is checked per call and recorded on the consultant sheet.

## 2. GDPR

### 2.1 Which personal data?
ZIM applications contain only a little personal data, but some of it is sensitive in a business sense:
- names, roles and qualifications of the client's project staff, and their planned person-months per work package;
- **gross salaries of named project staff**, because the cost plan needs them. This is the most sensitive personal data in the process;
- contact persons at the client;
- meeting notes and mails that may mention people.

Most of the content is **trade secrets** (technology, patents, financial figures), which is protected by the GeschGehG and NDAs, not by the GDPR. Both are handled together.

### 2.2 Data flow

```
Client documents + meeting notes
  → consultant enters them in the consultant app (target: hosted in the EU with n8n; in the MVP it runs on the consultant's computer)
  → project folder per client: inputs, project file, figures, project planning with salaries
  → AI roles via OpenAI API (target: EU project eu.api.openai.com, zero data retention; the MVP uses the standard endpoint and therefore synthetic data only)
  → web search: only anonymised topic queries, never client names or figures
  → figures from the web: downloaded from the cited page, shown with source; the consultant decides on use
  → code checks (no AI)
  → Word draft + consultant sheet + project file
  → consultant edits and signs off (Gate D)
  → client confirms the facts and submits
```
LangSmith traces contain inputs and outputs, so they run in the **EU region** (`eu.api.smith.langchain.com`, as already set up) with a short retention period.

### 2.3 Checklist

| Topic | Decision | Status |
|---|---|---|
| **Roles** | The client is the applicant. The consultancy processes client data to deliver the consulting contract. Whether it acts as controller or processor is clarified with the DPO; the contract states it | open: DPO |
| **Legal basis** | Art. 6(1)(b): processing to fulfil the consulting contract with the client. Staff data of the client: the client's legitimate interest in applying, passed on through the contract (Art. 6(1)(f)) | prepared |
| **Information (Art. 13/14)** | AI clause in the consulting contract and the privacy notice: which tools, where, no training on inputs | to draft |
| **Processors (Art. 28)** | DPA with OpenAI (API, EU project), with n8n hosting and with LangSmith | to sign before real data |
| **Third-country transfer** | OpenAI is a US company. EU data residency and zero retention limit the transfer. Basis: EU-US Data Privacy Framework or standard contractual clauses, per the DPA | to verify with DPO |
| **Hosted tools** | OpenAI states that hosted tools may not be available with regional processing in all regions. If web search does not run in the EU project, it runs in a separate project and receives **only anonymised topic queries** | to test in the pilot |
| **Data minimisation** | Only what the application needs. **Gap found on 04.12.2026:** names, qualifications and person-months go through the AI because Part C describes the staff, and salaries reach the AI when the client sends them in a mail or note that is entered as input. Fix before real data: salaries are entered only in the project planning (processed by code, never in a prompt), and inputs are checked for salary figures before a run. CVs are added at the end by the consultant | **open: to build** |
| **Storage location** | The project folders hold salaries and trade secrets. In the MVP they lie on the consultant's computer in a folder that a cloud sync service may copy. For the pilot: one defined EU storage location with access per project, covered by a DPA; no private sync folders | **open: to decide** |
| **Experience store (learning across projects)** | The app derives general rules from funding decisions and consultant feedback and uses them in later applications. Risk: details of one client appear in another client's application. Rule: only general rules without client names, technologies or figures; every rule is approved by a consultant before use; the client contract allows the use of anonymised lessons | in the design; contract clause to draft |
| **Third-party figures (copyright, not GDPR)** | Market charts from websites and reports are placed with source. A source line does not replace a licence: the consultant checks the terms of use or asks the publisher before submission | to add to the rules of use |
| **Retention** | Working copies and the project file are deleted 6 months after submission or rejection, unless the client asks for longer. AI provider: zero retention. LangSmith: 30 days | to set |
| **Rights of data subjects** | Requests go to the DPO. Because the project file is one file per project, access and deletion are simple | prepared |
| **DPIA (Art. 35)** | Probably not mandatory (no large-scale sensitive data, no profiling). We still write a **short DPIA** because new technology and a US provider are involved | to write in the pilot |
| **Security** | Access per project, EU hosting, encrypted transfer, no client data in prompts for tests. The API key belongs to the firm, not to a person, and is stored outside the code | partly in place |

### 2.4 Data classes: the rule of thumb for the whole firm

| Class | Examples | Allowed tools |
|---|---|---|
| 🟢 Public | guidelines, calls, Förderkatalog | any tool |
| 🟡 Internal / normal client data | contact data, project titles, notes | approved business tools with DPA, EU hosting |
| 🔴 Highly confidential | unpublished technology, patents, financials, CVs, salaries | only the approved copilot environment, minimal, with client consent; salaries never in a prompt |

**Until the DPAs are signed, the EU project is set up and the two open points above (salaries in prompts, storage location) are closed, the copilot runs only on public and synthetic data** (as in the MVP).

### 2.5 What changes with the Erfurt pilot

- **Fewer people, same duties.** One consultant and a deputy use the copilot. The DPAs, the AI clause in the client contract and the short DPIA are needed all the same, because the first real client is enough to trigger them.
- **Small numbers make people identifiable.** With about 10 applications per year, time logs and quality ratings in the pilot are in effect data about one employee. Agree the measurement with the consultant in writing, use it only for the evaluation of the tool, and involve the works council if there is one.
- **Every client decides.** Each of the about 10 clients is asked for consent to the use of the copilot before their application starts; a client who declines gets the conventional process.

## 3. Sources
- AI Act: Regulation (EU) 2024/1689; AI Omnibus (Regulation (EU) 2026/1744) published in the Official Journal on 24.07.2026, in force 27.07.2026 (Lewis Silkin, 27.07.2026; White & Case; Future of Privacy Forum). Art. 50 applies since 02.08.2026 (Sidley, 24.06.2026; Ropes & Gray, 08.2026). These are law-firm summaries; the consolidated text in the Official Journal decides.
- OpenAI data residency in Europe: openai.com/index/introducing-data-residency-in-europe; developers.openai.com/api/docs/guides/data-residency.
- Earlier assessment: `research/use_cases.md` §UC1 and §2, `n8n/knowledge/program/privacy_trust.md`.
