# Round 1: decision (keep / change)

*Glasbox, 30.11.2026*

## Decision
**We continue with UC1 "ZIM application copilot" as the MVP for Round 2.** UC2 (funding quick check) and UC3 (client campaigns) stay on the roadmap.

## Why
- **Largest lever:** writing is the biggest block of time. Business case: 6 → 1 consultant day per application (pilot target, not a result).
- **Evidence:** AI drafts much faster, but experts still score higher on quality (Blege 2026: 87.4 vs. 78.2 points). That supports the copilot model, in which the consultant makes the decisions.
- **PoC shows it works end to end:**
  - meeting notes → a structured Word draft in the consultancy's template;
  - a conversation guide for the next meeting;
  - an evidence check by code;
  - the acceptance test "nothing invented" passed (see `n8n/workflow_documentation.md`).
- **Timing:** the ZIM stop until early 2027 is the window to build a backlog.

## What we keep
- Program knowledge and project knowledge strictly separated; every project fact has a quote; gaps stay open.
- Code checks evidence and calculates; AI writes; the consultant approves.
- Public and synthetic data only until data protection is set up.

## What we changed during Round 1 (learnings)
| Before | After | Why |
|---|---|---|
| PoC v1: gap check with a traffic-light table | Full application draft in the Word template | Consultants work on the text, not on tables |
| LIFE SAP first | ZIM first | Smaller, German, high volume, reopening early 2027 |
| AI writes everything in one step | 4 agents: analyst, writer, reviewer, editor | Gap analysis before writing; independent review loop |
| Anti-hallucination rule made the text read like meeting minutes | Applicant's voice, fill-in gaps, marked technical derivation | Quality reads like an application |
| Rules applied by AI only | Critical rules also in code (camera question, "we" form, note coverage) | LLM output varies; code makes every error visible |

## Open for Round 2
- Read in the official FAQ, application notes and form structure. Blocked automatically by zim.de; must be added manually.
- Measure quality and time in the pilot (blind comparison, time logs).
- AI Act and GDPR: Art. 4 training, DPA with the model provider. We say **"prepared for"**, not "compliant" (checklist: `n8n/knowledge/program/privacy_trust.md`).
- Half-automated SOTA/market research from `n8n/knowledge/program/research_sources.md` (hits stay unchecked until Gate B → **R1**).
- **Expert-backed (v4.2):** Research + Strategy agents + Gates A–D (`expert_backed.md`) so seniors own funder fit, sources, client contact and sign-off.
- **Stack:** MVP stays on **n8n** (PoC frozen). Quality path = N2 + R1 fixtures, not LangGraph.

## Quality bar after Round-1 learnings (RotorFaser)
- Application body = evidenced sentences only; hypotheses and research on the consultant sheet.
- Every gap routed: client ask vs. public research vs. consultant judgment.
- Warning signals (low risk, “nothing comparable”, parallel funding) stay as client statements in the draft.
