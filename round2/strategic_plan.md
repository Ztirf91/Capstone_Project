# Strategic plan: from MVP to rollout

*Glasbox – Round 2, UC1 ZIM application copilot. Revised 03.12.2026: the pilot runs in the Erfurt branch only (about 10 staff, about 10 ZIM single-project applications per year, written by one consultant with the copilot). LIFE follows in Erfurt in year 2, the firm-wide rollout for several programmes in year 3. Dates depend on the ZIM reopening, which the ministry aims for in early 2027.*

## 1. Use case definition (summary)

| | |
|---|---|
| **Problem** | Writing applications is the largest block of senior consultant time. A ZIM application takes about 6 consultant days. Demand is rising and funding is tighter (ZIM stop since 07.07.2026) |
| **Solution** | A copilot that turns meeting notes and client documents into a source-checked ZIM draft, plus a consultant sheet with open questions and Gates A–D |
| **System type** | Decision support, human in the loop. The consultant decides, the AI drafts, code checks |
| **Stakeholders** | Chleo (CEO, decides), senior consultants (users), team leads, data protection officer, clients (confirm facts, are liable) |
| **Out of scope** | choosing the programme, submitting, sending mails to clients, deciding which client gets an application, inventing facts or costs |

## 2. Phases

| Phase | When | What happens | Gate |
|---|---|---|---|
| **MVP harden** | December 2026 | Add the official FAQ and form notes manually; evaluate 5 more synthetic cases; sign DPAs; Art. 4 training material | DPAs signed, 0 invented facts in all test runs |
| **Pilot Erfurt** | January–December 2027 (12 months) | The Erfurt branch: one consultant writes every ZIM single-project application of the year (about 10) with the copilot, with client consent; a trained deputy reviews every second one; time logs; in the first 8 weeks 5–10 past Erfurt applications replayed as a comparison; blind expert comparison | Mid-point check after 6 months; go / no-go after 12 months (section 3) |
| **Erfurt adds LIFE** | 2028 | The app is extended to LIFE SAP for €15,000 fixed (one past LIFE application replayed first); today 2 applications per year at €35,000, more overload the one consultant; with the copilot 4 at €20,000 fixed, plus success fee, in about the same total hours; fewer consultants from other branches needed, more of the work and the money stays in Erfurt | Time saved on LIFE ≥ 20%; price and volume together beat today's margin (`roi_and_risk.md` §4a) |
| **Firm-wide rollout** | from 2029 | All offices and several programmes: ZIM for all ZIM writers (about 120 applications per year), LIFE, then further programmes one rule set at a time; UC2 funding quick check as a lead magnet | Business case confirmed per programme |

**Why 12 months:** Erfurt writes less than one ZIM application per month. An 8-week pilot would see one or two cases, which decides nothing.

**If ZIM does not reopen in Q1 2027:** start with the replays of past Erfurt applications and with international ZIM calls (not affected by the stop); the 12 months count from the first real application.

## 3. Go / no-go after the pilot

| Criterion | Go if | Measured how |
|---|---|---|
| Effort | ≤ 1.5 consultant days per application (target 1). Minimum for a rollout: ≥ 12 h saved per application (the external anchor; `roi_and_risk.md` §4a) | time log per application, compared with the replays and with the branch's earlier time records |
| Quality | blind expert score not significantly below a conventional application | 3 experts, blind, as in Blege (2026) |
| Correctness | **0 invented facts**, 0 numbers without evidence | code check + expert review |
| Flagging | ≥ 90% of the issues confirmed by experts are flagged | expert list vs. consultant sheet |
| Adoption | the Erfurt consultant and the deputy want to keep working with it, and at least one other branch asks to join | usage log + short interview |
| Safety | no serious error reached a client | incident log |

**No-go** if any of the correctness or safety criteria fail. **Iterate** (pilot extended by 3 months) if effort or quality miss narrowly. With about 10 cases the result is an indication, not statistical proof; the decision rule is fixed before the pilot starts (risk R11).

## 4. KPIs after rollout

| KPI | Target | Source |
|---|---|---|
| Consultant hours per ZIM application | −30% in year 1 | time log |
| Applications per consultant per quarter | +25% | CRM |
| Share of drafts that need only small edits | ≥ 85% | consultant rating at Gate D |
| Invented facts reaching a client | 0 | incident log |
| AI cost per application | < €20 | LangSmith |
| Consultant satisfaction | ≥ 4 / 5 | quarterly survey |

## 5. People: how we talk to consultants

The biggest risk is not the technology. It is that experienced consultants feel replaced or stop checking.

1. **Message:** "The copilot takes the tedious part. You keep the story, the client and the sign-off." The goal is more and better applications, not fewer consultants. We measure hours saved, not headcount.
2. **Co-design:** the Erfurt consultant and the deputy shape the pilot, the prompts and the gates. Their feedback changes the product within days.
3. **Training (Art. 4):** 2 hours before the pilot: how the agents work, where they fail, why every sentence shows its origin.
4. **Visible wins:** after the first two applications, show the time logs and one before/after example to the whole branch; share the mid-point results with the other offices.
5. **Safety net:** a random second review of signed-off drafts during the pilot, so no one relies blindly on the AI.

## 6. The economic choice behind this plan

AI lowers the cost of writing an application for everyone who uses it. An established consultancy has three paths (calculation in `roi_and_risk.md` §5–6):

| Path | What the firm does | What follows |
|---|---|---|
| **1. Adapt and grow** | Implements AI, passes part of the saving on as a lower price, wins market share | More applications with the same people. A bold move |
| **2. Adapt and shrink** | Implements AI, keeps prices and volume | The same work needs fewer hours; without more business the saving only becomes money by cutting writers |
| **3. Leave it to others** | Does not implement AI | New entrants with AI copilots offer lower prices and take market share |

**This plan is path 1, taken in small steps.** The ZIM pilot shows whether the hours are really saved. The LIFE stage is the first price move: €20,000 instead of €35,000, four applications instead of two. It pays only through the additional applications, which is why the plan ties the lower price to a volume target.

**Why the firm can take path 1.** It holds what new entrants lack: years of applications, funding decisions and reviewer feedback, and consultants who know why applications succeed. The copilot collects this in its experience store, so each application improves the next.

## 7. Positioning in the market

Consultancy-backed AI platforms already exist (Grantific by Catalyze Group and Brainial, launched 31.03.2026, focused on EU programmes). Our position:
- **German programmes first** (ZIM, then state programmes), where international platforms are thin;
- **consultant-led service, not self-service software**: the client buys a better application, not a tool;
- **measured quality**: a blind comparison, reported openly. Most competitors claim quality, few measure it.

## 8. Decision we ask from Chleo

Approve the **12-month pilot in the Erfurt branch** (€15,000 fixed price for the build plus about €3,000 legal review, €290 per month and about €100 per application; about €22.5k in total for the year), starting January 2027, with the mid-point check after 6 months and the go / no-go criteria above. In the base case the saved hours return about €13.5k of this in the pilot year. The LIFE extension in year 2 (another €15,000) is a separate decision after the pilot: in expectation it adds about €34,600 margin per year and both investments are paid back during year 2; without a LIFE win the payback comes later (`roi_and_risk.md` §5). The firm-wide rollout is not part of the current calculation; `roi_and_risk.md` §6 sets out the economic choice behind it. The decision on LIFE and on the firm-wide rollout is taken after the pilot, not now.
