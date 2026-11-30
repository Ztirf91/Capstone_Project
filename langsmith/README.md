# LangSmith: "glass box instead of black box" for the ZIM copilot (PoC v4.1)

**Purpose:** show a sceptical client what the AI does and how the data flows. Every run of the copilot appears in LangSmith as a tree. For each step you can see exactly what went in, what came out, which model was used, and how long and how expensive it was.

## Trace structure
```
ZIM-Co-Pilot (PoC v4.1)                         metadata: case, model per agent, version · tags: glasbox, zim, <case>
 ├─ 0a Kundendaten (Project Knowledge)          exactly the client's notes and documents (M, N1, U1)
 ├─ 0b ZIM Knowledge Base (Program Knowledge)   public sources incl. status ("FAQ not retrievable")
 ├─ 1 Analyst & Gap Analysis                    input: which knowledge-base parts + client data → analysis, fundability, questions
 │    └─ OpenAI call                            exact prompt, JSON answer, tokens, cost, duration
 ├─ 2 Writer                                    + analysis → draft with evidence (sentence ↔ source ↔ quote)
 ├─ 3 Reviewer                                  original client data + draft → assessment, objections
 ├─ 4 Editor                                    draft + review → revised draft
 └─ 5 Belegprüfung (Code, keine KI)             evidence check by code (no AI): quotes, numbers, costing, status, questions, findings
```
**Feedback on the run** (code metrics, not AI judgement): `belege_ok_anteil` (share of valid evidence), `zahlen_ohne_beleg` (numbers without evidence), `offene_stellen` (open points), `rueckfragen` (questions), `einreichungsreif` (ready for submission), `menschlich_pruefen` (needs human check). Runs can be filtered and compared, e.g. case A vs. case B.

## How to run it
1. Add `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT` and, for EU accounts, `LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com` to `.env`.
2. Run:
   ```bash
   python n8n/run_copilot.py                                                        # case A: Prüfwerk Optronic (camera inspection)
   python n8n/run_copilot.py --fall n8n/knowledge/projektwissen/fall_b_faserkreis.json   # case B: warning signs
   ```
3. In LangSmith: Projects → (project from `.env`) → open the run and expand the tree.

**Note:** the trace comes from the Python runner. The runner executes the expressions and the code **from `n8n/workflow.json`**, so it is the same logic as in n8n; only the AI call is made from Python. A trace sent directly from n8n would need a self-hosted n8n with LangSmith environment variables.

## Lessons from setting it up
- On the first run, every request was rejected with "403 Forbidden".
- **Cause:** the LangSmith account is in the **EU region**, and the program called the US server.
- **Fix:** `LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com` (also documented in `.env.example`).

## Screenshots for the deliverable
- `langsmith_trace.png`: the expanded tree of a run
- `langsmith_feedback.png`: the run list with the feedback metrics (case A vs. B)

The evaluation of the earlier PoC v1 is archived in `archive/poc_v1_lueckencheck/langsmith/`.
