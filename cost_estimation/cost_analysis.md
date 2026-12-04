# Cost analysis: ZIM application copilot (UC1)

*Glasbox – Round 1. All figures are estimates or illustrative assumptions unless marked "measured". Nothing here is a verified result. The pilot (Round 2) has to measure them.*

## 1. Running costs per application

| Item | Basis | Per application |
|---|---|---|
| AI calls (4 agents, `gpt-5.4-mini`) | **Measured** in the PoC runs on 30.11.2026: ≈ $0.10–0.25 per full run (2 AI calls ≈ $0.12; 4 agents see `n8n/workflow_documentation.md` §6). Assumption: 3–5 runs per application (first draft + revisions) | **≈ €1–2** |
| Stronger writing model (optional, e.g. GPT-5.4 / Claude) | about 5–10× the token price | ≈ €5–15 |
| n8n | n8n Cloud Pro or self-hosted in the EU (≈ €50–100 per month), shared across all applications | ≈ €1 at 100 applications/year |
| **Total, technology** | | **≈ €2–20** |

**Conclusion:** the technology costs are negligible next to consultant time (€1,250 per day, assumption). The €100 "AI costs" used in the business case are a conservative upper bound.

## 2. One-off build costs (MVP, Round 2)

| Work package | Effort (days) | Cost at €800/day external* |
|---|---:|---:|
| Knowledge base complete (FAQ, application notes, official form structure, success examples) | 3 | 2,400 |
| Writing quality: section-by-section generation, stronger model, few-shot with approved examples | 4 | 3,200 |
| Second round (client answer → before/after changes) as a product, plus an interactive view | 5 | 4,000 |
| Consistency check of costs/work packages/milestones; costing with official ceilings | 3 | 2,400 |
| Data protection set-up: model provider with DPA, EU hosting, no training, deletion policy, access rights | 3 | 2,400 |
| Evaluation: 10 cases with answer key, time logs, blind expert comparison | 4 | 3,200 |
| Training (AI Act Art. 4) and rollout to 5 pilot consultants | 2 | 1,600 |
| **Total** | **24** | **≈ €19,000** |
| **Offer to the firm (fixed price, 04.12.2026)** | | **€15,000** |

\*Assumption. Internal staff cost of the consultancy (€75/h ≈ €600/day) would be ≈ €14,000. Plus a legal/data-protection review ≈ €2–4k (estimate).

## 3. Benefit and break-even (hypotheses)

*Revised 03.12.2026: the copilot is first tested in the Erfurt branch (about 10 staff, about 10 ZIM single-project applications per year). The full calculation is in `round2/roi_and_risk.md`.*

| Scenario | Assumption | Benefit per year |
|---|---|---|
| **Erfurt pilot, conservative** | 10 applications × 60 h, 30% time saved, €75/h | 180 h ≈ **€13.5k** |
| **Erfurt pilot, target (client view)** | 6 → 1 consultant day per application at €1,250 | **€6,150 less per application** (82%); at 10 applications ≈ €61.5k in capacity or price room |
| **Year 2, LIFE in Erfurt** (extension €15k fixed) | 4 applications at €20k fixed instead of 2 at €35k today, 30% time saved; success fee 5% of €2m at 20% probability | expected margin **+€34.6k** against today (fixed fees alone −€5.4k); 10 ZIM + 4 LIFE in 1,120 h instead of 1,100 h for 10 ZIM + 2 LIFE today |
| **Firm-wide, if rolled out later (not part of the current calculation)** | 120 ZIM-type applications × 60 h, 30% time saved, €75/h | ≈ 2,160 h ≈ **€162k** (ZIM only; incl. EU applications ≈ €250k, see `use_cases.md`) |

**Break-even of the MVP (offered at a fixed price of €15,000, plus ≈ €3k legal review and ≈ €4.5k running cost per year in the pilot):**
- Erfurt alone, conservative case: after about **2 years** (month 24);
- Erfurt alone, pilot target: after about **9 months**;
- ZIM and LIFE together (year 1 Erfurt ZIM, year 2 Erfurt adds LIFE: 4 applications at €20k instead of 2 at €35k), conservative case: **during year 2** in expectation; later if no LIFE application wins.

**Main uncertainties:**
1. Real time saved (H2, H8: measure in the pilot).
2. Quality in the blind comparison.
3. Acceptance among experienced consultants (R14).
4. ZIM application stop until early 2027.

Sources and assumptions: `research/use_cases.md` (UC1), `research/data_analysis.md` §2.8 (Blege 2026), `n8n/workflow_documentation.md`.
