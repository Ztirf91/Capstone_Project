# n8n POC: ZIM gap check (UC1, application copilot, stage 1)

*Glasbox – Round 1. Proof of concept for the application copilot (`research/use_cases.md`, UC1), applied to ZIM.*

| | |
|---|---|
| **Workflow file** | [workflow.json](workflow.json) (import into n8n: *Workflows → Import from file*) |
| **Nodes** | 4: form → AI → code check → result page |
| **Data** | 12 **synthetic** project profiles ([data/synthetic/zim_profiles.json](../data/synthetic/zim_profiles.json)); no real client data |
| **Rules source** | ZIM funding guideline 2025 (BAnz AT 05.12.2024), sections 3.1.1, 4, 4.1.1, 4.5.1, 4.5.2, 5.4.1, 6.1.1 → [zim_requirements.json](zim_requirements.json) |
| **Model** | OpenAI `gpt-5.4-mini`, reasoning effort medium, structured JSON output |
| **Evaluation** | [langsmith/](../langsmith/README.md): 10 test profiles with an answer key |

---

## 1. Why ZIM, and what the POC does

**Why ZIM rather than LIFE:**
- ZIM is the high-volume programme for Thuringian SMEs. The dashboard shows Thuringia's 5.0% share, and the application stop costs about €20m per year.
- Its project description is far shorter than LIFE's: roughly 10–30 pages, depending on the source, against 120.
- It is German, and the guideline has clear, checkable requirements.
- LIFE SAP stays in UC1 as the next stage.

**The POC covers stage 1 of the copilot: profile → requirements matrix → gap list → questions for the client → three draft sections.**

**Where the POC sits in the target workflow** (UC1, 10 steps, `research/use_cases.md`):
- **Covered:** steps 3 (map information to requirements), 4 (gaps and inconsistencies) and 6 (mark where human judgement is needed).
- **Partly covered:** steps 2, 5, 7 and 9.
- **Not covered:** document extraction (1), feedback loop (8) and approval (10).
- **The POC does not test the central hypothesis** (total human effort 6 → 1 consultant day at equal quality). That needs time logs and a blind expert comparison in the pilot.

**Design rule (from the use cases):** the tool does not judge whether a project deserves funding, and it does not choose the programme. It does the tedious checking, and the experienced writer decides.

---

## 2. Flow

```
[1 Form: project profile] → [2 AI: matrix + drafts] → [3 Code check, no AI] → [4 Result page]
```

| # | Node | Type | What it does |
|---|---|---|---|
| 1 | **Steckbrief erfassen** | n8n Form Trigger | A web form with 18 fields: what a consultant learns in the first meeting (company, size, dates, costs, starting point, goal, state of the art, approach, risks, work plan, staff and costs, financing, market, notes). |
| 2 | **KI: Matrix und Entwürfe** | HTTP Request → OpenAI Chat Completions | Sends the system prompt with **14 requirements from the ZIM guideline** and the profile as text. For each requirement the AI returns: verbatim quote, reason, **status** (`erfuellt` / `teilweise` / `fehlt`), question for the client. It also drafts three sections (goal and technical target criteria; state of the art and novelty; economic target criteria). Missing facts become `[OFFEN: …]`. The output is forced into a JSON schema. |
| 3 | **Prüfung ohne KI** | Code (JavaScript) | Deterministic checks, see §3. Builds the HTML report. |
| 4 | **Ergebnis anzeigen** | n8n Form (completion page) | Shows the report to the consultant in the browser: coverage %, hard rules, invented numbers, matrix, drafts. |

**Why an HTTP Request node rather than the OpenAI node:**
- The request body is then byte-for-byte the same as the one the evaluation script sends.
- `test_parity.js` proves this for all 12 profiles.
- LangSmith therefore measures exactly what the workflow does.

---

## 3. What the code check does (no AI)

| Check | Rule | Why |
|---|---|---|
| **Quotes are verbatim** | Every quote must appear word for word in the profile. | Catches invented or stitched-together evidence |
| **No invented numbers** | Every number in a draft (outside `[OFFEN: …]`) must appear in the profile. | The applicant is liable for every statement (§ 264 StGB, subsidy fraud) |
| **Matrix complete** | All 14 requirements assessed exactly once. | Nothing is silently skipped |
| **K1 cost ceiling** | Eligible costs ≤ €690,000 (single project, guideline 5.4.1) | Hard rule, so code, not AI |
| **K2 eligibility** | Fewer than 500 employees (3.1.1 a/b) | Hard rule |
| **K3 no early start** | Project start after the application date (4.5.2 b) | Hard rule; an early start excludes funding |
| **Coverage** | (met + ½ partly met) / 14 | One number for the writer |

---

## 4. The 14 requirements (from the guideline)

| ID | Requirement | Guideline |
|---|---|---|
| A1 | Starting point and problem | 6.1.1 b |
| A2 | Project goal understandable and verifiable | 4.5.1 |
| A3 | International state of the art, with concrete comparison solutions | 4.1.1 |
| A4 | Novelty: clearly exceeds the state of the art (quantified) | 4.1.1 |
| A5 | Considerable technical risk | 4, 4.5.2 e |
| A6 | Approach and R&D work | 4.1.1 |
| A7 | Work plan with schedule and milestones | 6.1.1 b |
| A8 | Staff and costs | 6.1.1 d |
| A9 | Financing of own contribution | 6.1.1 d |
| A10 | Incentive effect | 4, 6.1.1 a |
| A11 | Market: target customers and competition | 4.5.1, 6.1.1 e |
| A12 | Technical target criteria, quantified | 4.5.1 |
| A13 | Economic target criteria, quantified | 4.5.1 |
| A14 | No double funding | 4.5.2 a |

The exact "met if …" rule for each is in [zim_requirements.json](zim_requirements.json).

---

## 5. Set-up (about 15 minutes)

1. In n8n (Cloud or self-hosted): **Workflows → Import from file → `n8n/workflow.json`**.
2. Open node 2 and create an **OpenAI credential** with your own API key. Never put the key in the workflow.
3. Click **Test workflow**. The form opens. Paste one synthetic profile from `data/synthetic/zim_profiles.json`, e.g. T04 or T09.
4. The result page shows the report. Every node can be opened to see its input and output.
5. For the deliverable: take screenshots of the canvas and the result page and save them in `n8n/`.

If your n8n version does not show the result page, open the execution and look at the output of node 3. It holds the same report as JSON, and `bericht_html` holds the HTML.

---

## 6. Files

| File | Purpose |
|---|---|
| `zim_requirements.json` | 14 requirements and 3 code rules with guideline references (single source) |
| `prompt_system.md` | System prompt; `{{ANFORDERUNGEN}}` is filled from the JSON |
| `checks.js` | Deterministic checks. **The same file** runs in the code node and in the evaluation. |
| `build_workflow.py` | Generates `request_template.json` and `workflow.json` from the files above |
| `test_parity.js` | Proves that n8n and the evaluation send identical requests, and runs the code node with a dummy answer |

Rebuild after any change: `python n8n/build_workflow.py && node n8n/test_parity.js`

---

## 7. Limitations of the POC (on purpose)

- **Synthetic profiles only.** In production, client data would go through an approved environment with a data processing agreement (DPA), EU hosting and no training on our data (see `use_cases.md`, compliance section).
- **One programme type:** ZIM single R&D project. The specific rules for cooperation projects (person-month shares under 4.1.2, cooperation agreement) are not checked yet.
- **The rules are a structured reading of the guideline, not the official application form.** The current form on zim.de must be checked before the MVP.
- **Drafts cover 3 core sections, not a full 10–30-page description.**
- **The number check is strict:** "1.1 million" in the profile written as "1,100,000" in a draft counts as invented. That is the safer direction.
- **The AI never writes to the client.** The consultant decides what is asked and sent.
- **AI Act:** minimal risk (not Annex III), Art. 4 AI literacy for users. The result page marks the output as AI-assisted.
