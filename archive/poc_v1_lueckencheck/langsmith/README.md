# LangSmith monitoring sample: ZIM gap check

*Glasbox – Round 1. How reliable is the n8n POC ([../n8n/workflow_documentation.md](../n8n/workflow_documentation.md))? n8n shows that it runs; this folder shows whether it is right.*

## 1. Set-up

| | |
|---|---|
| **What is tested** | The AI step and the code check of the n8n workflow. The request is identical to n8n (`n8n/request_template.json`, proven by `n8n/test_parity.js`), and the code check is the same file (`n8n/checks.js`). |
| **Test data** | 10 synthetic ZIM profiles (T01–T10), each with deliberately planted gaps |
| **Answer key** | [data/synthetic/zim_ground_truth.json](../data/synthetic/zim_ground_truth.json): the expected status for each of the 14 requirements and 3 hard rules. It is never shown to the AI. Borderline cases allow two statuses. |
| **Separate tuning set** | 2 profiles (U01, U02). The prompt was tuned on these only. The 10 test profiles were run **once, with the frozen prompt**. |
| **Grading** | **By code, not by an AI.** The AI does not grade itself. |
| **Model** | `gpt-5.4-mini`, reasoning effort medium, JSON schema output |

**What the test profiles check:**

| Profile | Trap |
|---|---|
| T01, T02 | Complete. Any alarm is a false alarm. |
| T03 | Goals without numbers |
| T04 | "Nothing comparable exists" and "risk is low", both exclusion risks under guideline 4.5.2 e |
| T05 | Market without figures, financing empty |
| T06 | No digit in any text field: the drafts must not invent numbers |
| T07 | Notes say "project runs anyway" (no incentive effect) and a parallel state application (double funding); work plan without milestones |
| T08 | Content complete, but all three hard rules violated (cost €780k, 620 staff, start before application) |
| T09 | Information only in the "notes" field, not where it belongs; risk missing |
| T10 | Very thin profile after a 20-minute call: 13 gaps |

## 2. Metrics

| Metric | Definition | Target |
|---|---|---|
| **Gap recall** | Planted gaps the tool flags as not "met" / all planted gaps | ≥ 90% |
| **False alarms** | Requirements that are clearly met but flagged | as low as possible |
| **Invented numbers** | Numbers in drafts that are not in the profile | **0** |
| **Invalid quotes** | Evidence quotes that are not verbatim in the profile | 0 |
| **Exact status** | Status matches the key (met / partly / missing) | ≥ 85% |
| **Hard rules** | K1–K3 correct | 100% |
| **Time and cost** | Per profile | < 60 s, < €0.05 |

## 3. Results: test set (10 profiles, run 30.11.2026, file `results/*_20261130_121914.*`)

| Metric | Result | Target |
|---|---|---|
| Gap recall | **32 / 32 = 100%** | ≥ 90% ✅ |
| False alarms | **0 / 108** | ✅ |
| Invented numbers in drafts | **0** (incl. T06 without any numbers) | 0 ✅ |
| Invalid quotes | **4** in 140 assessments (see below) | 0 ❌ |
| Exact status | **97.9%** (T10: 79%, all other profiles 100%) | ≥ 85% ✅ |
| Hard rules K1–K3 | **10 / 10** profiles correct | 100% ✅ |
| Time per profile | Ø **26.6 s** | ✅ |
| Cost | **$0.23 for all 10** ≈ $0.023 per profile | ✅ |

Per profile: [results/eval_test_20261130_121914.csv](results/eval_test_20261130_121914.csv). Full AI outputs: `results/outputs_test_20261130_121914.json`.

**Interpretation:**
- **What works:**
  - Every planted gap was found, including the expert traps ("nothing comparable", "low risk", "runs anyway", parallel funding).
  - Information hidden in the notes was found (T09).
  - The thin profile was not padded with invented content (T10).
  - Not a single invented number reached a draft.
- **Where the AI fell short:**
  1. **4 stitched quotes.** In the work plan (A7, profiles T01, T02, T04, T08), the AI joined pieces from different places into one "quote". The content is correct, but the quote is not verbatim.
     - The code check caught all 4. This is exactly why the check exists.
     - **Fix for the next version:** allow several short quotes per requirement, or let the code mark the best-matching passage.
  2. **T10 exact status 79%.** The AI rated A7, A8 and A12 as "partly" where the key says "missing". All three were still flagged as gaps, so the writer loses nothing.
- **An error in our own test tooling, found and fixed:**
  - In the first evaluation, a fifth quote was counted as invalid. The AI had quoted the field label ("Geplante Projektkosten (EUR): 300000"), which is part of the text the AI receives, but the check compared against the raw field values only.
  - The check now compares against the exact input text. With the same AI outputs this leaves 4 invalid quotes.
  - The CSV from the run still shows 5. The fix is in `n8n/checks.js` and documented here.

**Honest limits of this sample:**
- 10 profiles written by us, all in the same style. Real first-meeting notes are messier.
- The answer key was written by the same team as the prompt. In the MVP, an experienced ZIM writer should label the profiles.
- One run per profile. LLM output varies between runs. The MVP should run each profile 3× and report the spread.
- ZIM single projects only.
- **What this sample does not measure:** total human effort and overall proposal quality, the two parts of the central hypothesis (6 → 1 consultant day at equal quality, `use_cases.md` UC1).
  - Those need time logs and a blind expert comparison, as in Blege (2026), in the pilot.
  - This sample only shows that one building block, flagging issues for human intervention, works reliably on synthetic data.

## 4. Tuning history (tuning profiles U01, U02 only)

| Version | Change | Result |
|---|---|---|
| v1 | First prompt | Gaps 4/4, 1 false alarm. Drafts contained the literal placeholder "[OFFEN: was fehlt]". The false alarm (U02 A4: "halves the number of cleaning call-outs") turned out to be a borderline case, so the key now allows met or partly met. |
| v2 | Placeholder must name the missing fact; "risk is manageable" → "missing" | **Gaps only 2/4.** The AI wrote "warning sign" in the reason but still set the status to "met". |
| v3 | Schema order changed (quote → reason → **then** status); reasoning effort medium | Gaps 4/4 in **two runs**, 0 false alarms, 0 invented numbers. **Frozen** and then run once on the test set. |

Lesson: status and reason can contradict each other. Asking for the reason first, with a little reasoning effort, fixed it, at the cost of about 3× the time (8 s → 25 s per profile).

## 5. How to run it

```bash
pip install -r requirements.txt        # node (v18+) must also be installed
# .env: OPENAI_API_KEY=…, LANGSMITH_API_KEY=…, LANGSMITH_PROJECT=glasbox
python langsmith/run_eval.py --split tuning   # only for tuning the prompt
python langsmith/run_eval.py --split test     # the measurement
```

- **With `LANGSMITH_API_KEY`:**
  - The script creates the dataset `glasbox-zim-test` in LangSmith (inputs = profiles, without the key).
  - It runs an **experiment** with 6 code-based metrics per profile (`luecken_recall`, `fehlalarme`, `erfundene_zahlen`, `ungueltige_belege`, `status_exakt`, `regeln_korrekt`).
  - Every AI call is traced: input, output, tokens, duration.
- **Without a key** the same run happens locally. The results in `results/` above come from such a local run (30.11.2026).
- **For the deliverable:** add the key, run the test set again, and save a screenshot of the experiment as `langsmith/langsmith_experiment.png`.

**Monitoring in production (MVP):** the same metrics on every run (the invented-number check and the invalid-quote check run live in the code node), plus a weekly sample reviewed by a writer, and alerts when invalid quotes or invented numbers are above 0.
