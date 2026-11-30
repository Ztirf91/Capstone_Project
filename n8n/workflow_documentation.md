# n8n PoC v4: ZIM application copilot with a central knowledge base and four AI agents (UC1)

*Glasbox – Round 1. Earlier versions are archived: [archive/poc_v1_lueckencheck](../archive/poc_v1_lueckencheck/README.md) and [archive/poc_v2_vollversion](../archive/poc_v2_vollversion/). The prompts of v3 are in `archive/poc_v3_prompts/`.*

## 1. What the consultant gets
The consultant enters what they have after the first meeting: master data, meeting notes, an optional outline, and ticks for the documents already in hand. About 5 minutes later the result page shows:

1. **A structured ZIM application draft as a Word file.** It uses the consultancy's working template:
   - A1–A9 project description;
   - B1–B4 market launch concept;
   - C work packages, with staff effort calculated by code;
   - D internal checklist.

   Missing facts stay **inline as precise gaps** (`[OFFEN: …]`), never invented.
2. **A first assessment of fundability** (agent 1), per funding condition and exclusion criterion, with the guideline section.
3. **A technical assessment of the draft** (agent 3) on 7 criteria, rated *strong / adequate / weak / missing*.
4. **Prioritised questions for the client**, grouped by contact person, each with its purpose and the sections it completes.
5. **An evidence check (code):** quote found, number backed by evidence, every note bullet used, costing calculated.
6. **Open points that need human expert judgement:** technical derivations to confirm, assessments for the reviewer.
7. **Status:** a draft with gaps is always marked **"NOT READY FOR SUBMISSION"**.

## 2. Architecture
```
Form (project knowledge) ──► [ZIM Knowledge Base] ──► KI 1 Analyst & gap analysis ──► KI 2 Writer ──► KI 3 Reviewer ──► KI 4 Editor ──► code: evidence check + Word + view ──► result page ──► consultant approves
                                   ▲                              ▲              ▲                ▲
                                   └──────────── central ZIM knowledge base (program knowledge) ──┘
```
| Agent | Task | Gets | Output (JSON) |
|---|---|---|---|
| **1 Analyst & gap analysis** | Sorts the client information, checks fundability, finds gaps and contradictions, asks questions | Project knowledge + rules + schema + evidence policy | facts by section, fundability, gaps, contradictions, questions |
| **2 Writer** | Writes the draft section by section in the applicant's voice, following the argument structure of the schema; gaps as fill-in placeholders; technical derivation marked | Project knowledge + analysis + schema + rules + policy | sections with evidence (sentence ↔ source ↔ quote ↔ type), costing figures |
| **3 Reviewer** | Critical ZIM evaluator; **sees the original client information**, not only the draft | Project knowledge + draft + criteria + rules | assessment of 7 criteria, objections with improvement, questions, points for human judgement |
| **4 Editor** | Revises the draft based on the review; keeps the evidence; leaves gaps that cannot be closed open | Project knowledge + draft + review | full final draft + change log |

The architecture follows Blege (2026), reduced to four roles with one reviewer–editor loop. All agents use the same knowledge base, with different instructions per role. The model is `gpt-5.4-mini` (writer: reasoning medium; others: low; see `model_config.json`).

## 3. Central knowledge base: program knowledge vs. project knowledge
**Program knowledge** (`knowledge/program/`) decides *what* is needed.
- In n8n it sits in its own node, **"ZIM Knowledge Base"**, directly after the form.
- Its output holds: `quellen`, `zim_rules`, `zim_application_schema`, `zim_reviewer_criteria`, `evidence_policy`, `prompts` (per agent) and `code_basis` (Word template).
- All four agents and the evidence check read from there. There is no vector database.
- To change it: edit the files in `knowledge/program/`, then run `python n8n/build_workflow.py` and import again.

| File | Content |
|---|---|
| `zim_rules.md` | Funding conditions, exclusion criteria, application content, costs and funding rates (single projects: 25–45%, max €690k eligible, contracts to third parties ≤ 35% of direct staff costs, other costs ≤ 100% of staff costs). Each rule is marked as **[V] binding with its guideline section**, [E] official explanation, or [Q] derived quality criterion. |
| `zim_application_schema.json` | **Derived application schema** = Word template A1–A9, B1–B4, C, with guiding questions and an **argument structure per section**. Clearly labelled: no verified current form for single projects. |
| `zim_reviewer_criteria.md` | 7 evaluation criteria with a review question and basis |
| `evidence_policy.md` | Rules for evidence and against hallucination (for all agents) |
| `sources.json` | Source register with status |
| `vorlage/…docx` | Word working template |

**Project knowledge** (form: master data M, notes N1, documents U1) is the only source of facts about the project.

**Sources (`sources.json`):**
- **ZIM guideline 2025:** read in. The local version is v6; the content is the same as the published version.
- **ZIM FAQ on R&D projects** and the **single-project dossier** on zim.de: **NOT RETRIEVABLE**. Bot protection (Radware) blocks automated access. Nothing from them was invented. To be added manually from the browser.

## 4. Evidence check and protection against hallucination (code, no AI)
| Check | Type |
|---|---|
| Source ID exists; quote appears word for word in the cited document | **The source exists** (deterministic) |
| Every number in the sentence appears in the quote (dates normalised) | deterministic |
| Text in the "we" form taken from the notes | deterministic |
| Every note bullet is used in the draft | deterministic |
| Technical derivation without numbers; marked "to confirm" | deterministic + human |
| Person-months, contracts, share of costs calculated by code (no rates estimated) | deterministic |
| Code rule: own prior work without a measured value → question for value and cause | deterministic |
| **Does the source support the claim in substance?** | **Reviewer (AI) + consultant** |
| Notes from the master data: costs ≤ €690k, < 500 staff, no early start | deterministic |

## 5. Starting it
- **In n8n:**
  1. Import `n8n/workflow.json` (8 nodes, name "Glasbox PoC v4.1 …").
  2. Select the **OpenAI credential** in all **four** AI nodes.
  3. Press Ctrl+S, then Execute workflow, then fill in the form.
  4. After about 5 minutes the result page appears in the form tab, with the Word download.
  5. If the download button does not work: node "Belegprüfung + Antrag" → Binary → `antrag`.
- **Without n8n:** `python n8n/run_copilot.py` runs the logic from `workflow.json` with real AI calls. It writes `demo/ergebnis.html`, `demo/Antragsentwurf_Demo.docx` and `demo/ergebnis.json`, and sends LangSmith traces if a key is set. Then run `node n8n/test_akzeptanz.js`.
- **Test case:** a fictional dossier (`knowledge/projektwissen/demo_dossier.json`). Some target parameters and evidence are **deliberately missing** (false-alarm rate, measurement method, state of the art, market).

## 6. Test run on 30.11.2026 (real AI calls, logic from `workflow.json`)

| Measure | Value |
|---|---|
| Runtime | 186 s (analyst 28 s, writer 102 s, reviewer 16 s, editor 39 s) |
| Cost | ≈ $0.20 (33k input / 31k output tokens) |
| Status | **NOT READY FOR SUBMISSION** (correct, because information is missing on purpose) |
| Fundability (analyst) | *unclear*, with the criteria listed one by one |
| Assessment (reviewer) | technical risk *strong*; innovation, work plan, compliance *adequate*; state of the art, target parameters, commercial use *weak* |
| Draft | 14/14 sections, Ø 78 words (v3: ≈ 40); 11 precise gaps; 14 editor changes |
| Evidence | 49; 2 with a finding (1 quote not verbatim, 1 sentence in the "we" form); 28 valid but reworded by the editor ("not anchored to the sentence") |
| Questions | 14 (engineering 8, management 5, research 1), including the camera-test question with value and cause |
| Human judgement | 12 points (technical derivations to confirm + assessments for the reviewer) |
| Word | 16 pages, opens in Word without errors |

**Acceptance test A1–A12** (`demo/akzeptanztest.txt`): **11 of 12 passed.**
- **A12 (Ø ≥ 80 words per section) narrowly missed** at 78 words.

**Test heuristics corrected along the way** (the AI output was not wrong):
- A1: a number in the *same* clause as "false alarm" (earlier: anywhere in the sentence);
- A3: "wird genannt" counts as an attribution;
- A6: an objection whose passage the editor reworded is visible, not an error.

**Weak points that remain:**
- The AI still occasionally copies a note sentence in the "we" form. The code marks it red.
- The editor rewords sentences but keeps the old evidence wording. That is shown as "not anchored to the sentence". The editor prompt was tightened, but not yet verified with a new run.

## 7. Limits
- The FAQ and the single-project dossier could not be retrieved; the schema is derived, not the official form.
- One review–editor loop only. LLM output varies from run to run; the figures come from single runs.
- **No web research:** the state of the art stays open as a research question.
- **The n8n result page download link is untested** (binary fallback, see §5).
- **The draft is never ready for submission without approval by the consultant.**
