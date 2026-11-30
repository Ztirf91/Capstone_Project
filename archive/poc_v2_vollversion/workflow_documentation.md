# n8n PoC v2: ZIM application copilot (UC1)

*Glasbox – Round 1. This PoC replaces PoC v1 ("ZIM gap check": profile → 14 criteria → traffic-light table), which is archived in [archive/poc_v1_lueckencheck/](../archive/poc_v1_lueckencheck/README.md).*

## 1. What the consultant experiences

1. **Input after the first meeting.** The consultant enters what they actually have: a few master data fields, free-text meeting notes and, optionally, approved project documents.
2. **First draft.** About 2–3 minutes later, the consultant gets a **fully structured first draft of the technical project description** for a ZIM R&D single project (FuE-Einzelprojekt). Every section is written out as far as the documents allow.
3. **Evidence and objections at the passage.** Clicking a section shows:
   - the **evidence** for each statement (source document + verbatim quote + code check);
   - the **reviewer's objections**, anchored to the exact passage;
   - **open points** and **suggestions** that the AI is not allowed to put into the text on its own.
4. **Prioritised questions.** A short list says who can close each gap: client engineering, client management, desk research, or a decision for the consultant.
5. **Second round.** The consultant enters a confirmed client answer once.
   - The copilot finds every affected section and proposes consistent changes as **before/after** comparisons.
   - The consultant can **accept, edit or reject** each change.
   - Passages the consultant has edited by hand stay unchanged until they agree.
   - Nothing is sent to the client and nothing is submitted.

**Demo without n8n:** open [demo/copilot_demo.html](demo/copilot_demo.html) in a browser.
- It shows the **recorded real run** of the fictional case (round 1 + round 2), with the same view as in n8n.
- In demo mode, the second round works for the recorded answer only.

## 2. Two knowledge sources, kept apart

| Knowledge | Folder | Used for | Must never … |
|---|---|---|---|
| **Funding knowledge** | `knowledge/foerderwissen/` | What belongs in the application: outline, guiding questions, guideline rules with section numbers | … supply facts about the project |
| **Project knowledge** | `knowledge/projektwissen/` + input | The only source of facts about company and project: master data (M), notes (N1), documents (U1…), confirmed answers (A1…) | … be mixed with examples from other projects |

**Source register:** [knowledge/foerderwissen/quellen.json](knowledge/foerderwissen/quellen.json), with role, version and status per source.

| Source | Status |
|---|---|
| ZIM guideline 2025 (of 28.11.2024, BAnz 11.12.2024, valid from 01.01.2025) | **Read in.** 11 rules with verbatim excerpts, section numbers and type: *funding condition / exclusion criterion / cost ceiling / mandatory content*, kept apart → [richtlinie_regeln.json](knowledge/foerderwissen/richtlinie_regeln.json) |
| FZD application structure for single projects / "In 3 Schritten zum ZIM-Antrag" | **Not read in.** zim.de blocks automated access with a bot check, and we did not try to get around it. |
| ZIM FAQ on R&D projects | **Not read in** (same reason) |
| "Hinweise für die Antragstellung von FuE-Einzelprojekten" | **Not read in** (same reason) |
| Approved success examples (e.g. EP 067, EP 077) | Optional; **not used.** The PoC works without them. |

**The outline is therefore a working outline**: [gliederung_zim_ep.json](knowledge/foerderwissen/gliederung_zim_ep.json), v1.
- It has 10 sections derived from guideline sections 4, 4.1.1, 4.5.1, 4.5.2 and 6.1.1, including work packages with effort, period and milestones.
- It is clearly labelled as a working outline everywhere.
- **Before the MVP it must be matched to the official FZD field structure** (e.g. a PDF export from an authorised FZD account).

**Corrections compared with v1:**
- **€690,000** is the ceiling of *eligible costs* for a single project (5.4.1). Higher total costs produce a *note*, not "inadmissible".
- **The incentive-effect question now reads:** *"Was würde sich ohne Förderung an Startzeitpunkt, Umfang oder Ausgaben ändern?"* (What would change without funding in start date, scope or spending?)

## 3. Four AI roles in n8n

```
GET  /zim-copilot              → [Antragsansicht öffnen] → [Ansicht ausliefern]                     (the view, HTML)
POST /zim-copilot/entwurf      → [Auftrag Redakteur] → (1 Redakteur) → [Belegprüfung + Auftrag Prüfer] → (2 Fachlicher Prüfer)
                                 → [Auftrag Rückfragen-Agent] → (3 Rückfragen-Agent) → [Antragsentwurf zusammenstellen] → [Entwurf zurückgeben]
POST /zim-copilot/ueberarbeiten→ [Auftrag Überarbeiter] → (4 Überarbeiter) → [Änderungen prüfen] → [Vorschläge zurückgeben]
   (…) = OpenAI call (HTTP Request)   […] = code node, no AI
```

| Role | Task | Structured output |
|---|---|---|
| **1 Editor** (Redakteur) | Maps the project information to the outline and writes a coherent first draft | 10 sections. Each has: text, `aussagen` (sentence ↔ source document ↔ verbatim quote ↔ type, e.g. "own prior work"), open points, suggestions for confirmation |
| **2 Technical reviewer** (Prüfer) | Reads like an evaluator. Does the evidence support the claim? Unsupported conclusions, funding requirements, contradictions, warning signs | Objection with **verbatim passage**, category, guideline rule, what is missing, severity |
| **3 Questions agent** (Rückfragen-Agent) | Bundles and prioritises; decides who can close a gap | Question, addressee (client engineering / client management / desk research / consultant), priority, affected sections |
| **4 Reviser** (Überarbeiter) | Works a confirmed answer into the draft and checks all sections for follow-on changes | Before/after per passage, new evidence from the answer, still open, answered questions |

All four use the same model (`gpt-5.4-mini`, reasoning effort medium; see `model_config.json`) with different prompts ([prompts/](prompts/)). Each output is forced into a JSON schema.

## 4. "Nothing invented": the deterministic checks (code, no AI)

Every substantial statement either has a traceable source, is marked as a suggestion for confirmation, or stays `[OFFEN]`.

| Check | Where | Result |
|---|---|---|
| The quote appears **word for word** in the cited document | after the editor and the reviser | evidence flagged ⚠ |
| Every **number** in the sentence appears in its quote (dates normalised) | same | ⚠ "number not in quote" |
| Every number in the section text is covered by checked evidence | after the editor and the reviser | "numbers without evidence" |
| A **calculation** (if any) can be recomputed, and its inputs are documented | same | ⚠ "calculation wrong" |
| The reviewer's passage really exists in the text | after the reviewer | marked in the view |
| The reviser's "before" passage still matches the current text (protects manual edits) | after the reviser + in the view | the change cannot be applied |
| K1 eligible costs ≤ €690k (note) · K2 < 500 staff for a single project · K3 project start after the application date | master data | chips in the header |

**Whether a quote *carries* the claim in substance** (no conclusion going beyond it) is the reviewer's job (category "Beleg trägt Aussage nicht", evidence does not support the claim). Code cannot decide this.

## 5. Starting the demo

**A. Without n8n (fastest):** open `n8n/demo/copilot_demo.html` by double-click. Recommended order:
1. Click section **2**. It shows the evidence, and the "Einwände" (objections) tab shows the reviewer's objection to the competitor claim.
2. Rückfragen (questions) list: in the question about the false-alarm rate (pre-filled), click **"Änderungen vorschlagen lassen"** (have changes proposed).
3. Check the before/after comparisons, then **accept**, **edit** or **reject**.
4. Optional: first click "Bearbeiten" (edit) on a section and change something by hand. A proposal for that passage then shows a warning and is not applied.

**B. Live in n8n (self-hosted or n8n Cloud):**
1. Import `n8n/workflow.json` (*Import from file*).
2. In the three nodes **1 Redakteur, 2 Fachlicher Prüfer, 3 Rückfragen-Agent** and **4 Überarbeiter**, select an **OpenAI credential**. The key is never stored in the workflow.
3. **Activate / publish** the workflow. The production webhooks are needed because the view calls two more webhooks.
4. Open in the browser: `https://<your-n8n>/webhook/zim-copilot`. The input form appears.
5. Click "Fiktives Demo-Dossier laden" (load fictional demo dossier), then "Erstentwurf erstellen" (create first draft). That takes about 2–3 min: three AI calls in a row.
6. Enter an answer to a question, then click "Änderungen vorschlagen lassen".

**C. Without n8n, with your own AI calls (same steps as the workflow):**
```bash
python n8n/run_copilot.py runde1     # demo dossier → n8n/demo/runde1.json (+ raw AI answers)
python n8n/run_copilot.py runde2     # demo answer   → n8n/demo/runde2.json
python n8n/build_workflow.py         # rebuilds workflow.json, app, demo view
node n8n/test_parity.js              # n8n code nodes == runner (with the recorded AI answers)
node n8n/test_akzeptanz.js           # acceptance test "nothing invented"
```

## 6. Files

| File | Content |
|---|---|
| `workflow.json` | n8n import (generated by `build_workflow.py`; do not edit by hand) |
| `copilot_core.js` | **Single source of the logic:** build requests, all code checks. Embedded in every code node; the runner calls it via `copilot_cli.js`. |
| `prompts/1_redakteur.md` … `4_ueberarbeiter.md` | The four roles |
| `knowledge/foerderwissen/` | Source register, guideline rules, working outline |
| `knowledge/projektwissen/demo_dossier.json` | Fictional dossier (Prüfwerk Optronic GmbH, Ilmenau) incl. the client answer for round 2 |
| `app/copilot_app.html` | Main view (source). `app/copilot_live.html` = the version served by n8n. |
| `demo/` | Recorded run: `runde1.json`, `runde2.json`, raw AI answers `roh_*.json`, `copilot_demo.html`, `akzeptanztest.txt` |
| `run_copilot.py`, `copilot_cli.js` | Runner outside n8n (LangSmith tracing when `LANGSMITH_API_KEY` is set) |
| `test_parity.js`, `test_akzeptanz.js` | Tests (see §7) |

## 7. What was actually run and checked (30.11.2026)

| Step | Status |
|---|---|
| Rounds 1 and 2 with the fictional dossier, real AI calls (`gpt-5.4-mini`) via `run_copilot.py` | ✅ run; results in `demo/` |
| **Parity:** the code nodes from `workflow.json`, replayed with the recorded AI answers, give **exactly** the runner's result (rounds 1 and 2) | ✅ `test_parity.js` passed |
| **Acceptance test "nothing invented"** A1–A8 on the real AI outputs | ✅ all 8 passed (`demo/akzeptanztest.txt`) |
| Workflow structure (16 nodes, all connections, JS syntax of all code nodes and the view) | ✅ checked |
| Demo view rendered in a headless browser: round 1, plus round 2 with an accepted change | ✅ screenshot checked |
| **Import and live run in a real n8n instance** | ❌ **not done.** There was no login to the course instance. Please run it once as in §5 B. |
| LangSmith traces | ❌ no `LANGSMITH_API_KEY` in `.env`. Tracing is built in, but has not been sent to LangSmith yet. |

## 8. Results of the demo run

**Round 1** (notes → first draft), runtime 132 s:

| Measure | Value |
|---|---|
| Sections filled | **10/10** |
| Evidence items (sentence ↔ source ↔ quote) | 25, of which **3 with a code finding** |
| Numbers in the text without evidence | 2 (both in a sentence with a finding) |
| Reviewer objections | 8, all **anchored to a passage that exists in the text** |
| Prioritised questions | 10 (client engineering / client management / desk research) |
| Cost | ≈ $0.11 (12k input / 22k output tokens) |

**Round 2** (client answer on the false-alarm rate → proposed changes), runtime 13 s:
- 6 sections affected (1–6).
- Question F1 recognised as answered.
- 1 of 6 proposals with a code finding.
- Cost ≈ $0.01.

**What the code findings show:** they are real AI errors, not false alarms.
- In 3 places the editor stitched quotes together from separate places, or cited a statement from one source that partly comes from another.
- In round 2, one sentence mixes the new answer with older target values.
- The view marks these items with ⚠ for the consultant. **This is exactly why code checks run after every AI step.**

**Acceptance case** (note: "Beim Kameratest auf blanken Metallteilen hatten wir zu viele Fehlalarme", i.e. too many false alarms in the camera test):
- **Draft:** "Beim bisherigen Kameratest auf blanken Metallteilen traten nach Angaben des Unternehmens zu viele Fehlalarme auf." It carries the type *own prior work*, has no rate, and gives no cause.
- **Competitor claim:** stays as "Nach Angaben von Hr. Berger …" (according to Mr Berger). The reviewer objects ("evidence does not support the claim"), and a desk-research task is created.
- **Question F1 (priority 1, client engineering):** "Haben Sie den bisherigen Kameratest auf blanken Metallteilen quantitativ gemessen …? Ist die Ursache dafür bereits bekannt, oder soll sie erst im FuE-Projekt untersucht werden?" (Did you measure the camera test? Is the cause known, or is it to be investigated in the project?)
- **After the answer:** "18 %" and "500 Ventilkolben" (valve pistons) appear with evidence from A1. The cause stays a *presumption* ("Das Unternehmen vermutet …", the company presumes), and the open question becomes the subject of the R&D project.

**What went wrong along the way, and was fixed:**
1. The first runs copied note sentences in the "we" form. The editor and reviser prompts now forbid this.
2. The questions agent missed the camera question once, because it only saw the objections. It now also gets the draft.
3. The reviewer rated "smaller without funding" as insufficient. The rule note now makes clear that all three variants of the incentive effect count.
4. The code check treated dates written differently as unsupported. Dates are now normalised.
5. My acceptance test split sentences after "Hr.". That is fixed too.

**Variance:** the same prompt gave somewhat different drafts in each run. In one earlier run the camera question was missing, which led to fix 2. The figures above come from a single run, and the MVP needs several runs per case.

## 9. Limits of this PoC

- **Working outline, not the verified FZD field structure.** FAQ and the application notes are not read in yet (zim.de blocks automated access).
- **Fictional case only.** No real client data, and no success examples.
- **No desk research yet.** Statements about the international state of the art stay `[OFFEN]`, with a research task as a question. In the MVP, a separate source package per client case is planned (data sheets, publications, DEPATISnet patents with number, date, passage and verified property).
- **One run per role.** LLM output varies; the MVP should run several times and compare.
- **The view keeps its state in the browser only.** There is no storage, versioning or login yet. For a real case that means a document store with access rights, an audit log and a data processing agreement (DPA) with the model provider.
- **Code checks find untraceable quotes and numbers, not every misinterpretation.** That is why the technical reviewer exists, and why the consultant has the final say.
