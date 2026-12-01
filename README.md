# Glasbox — transparent funding copilot (MVP v1)

AI consulting pitch for "Chleo", CEO of a ~100-person innovation & funding consultancy (fictional, modelled on the public profile of the segment).

**Status:** Round-1 PoC is done. **`n8n/` is the working MVP** for UC1 (ZIM application copilot), expert-backed with Gates A–D.

| Folder | What is there |
|---|---|
| `research/` | Sector research, opportunities & risks, use cases |
| `data/` | Public datasets (sources + licences in `sector_research.md`) and synthetic data (labelled) |
| `dashboard/` | Tableau dashboard + documentation |
| `n8n/` | **MVP v1: ZIM application copilot.** 6 agents (analyst → research → strategy → writer → reviewer → editor) → class-1 Word draft + consultant sheet with Gates A–D. Round 2: client answers as `N2`. See `n8n/workflow_documentation.md`, `knowledge/program/expert_backed.md` |
| `langsmith/` | Monitoring: trace tree per AI role, metrics measured by code. See `langsmith/README.md` |
| `archive/` | Earlier PoC versions (v1 gap check, v2 full version) |
| `cost_estimation/` | Cost analysis and timeline |
| `feedback/` | Round 1 decision (keep / change) |
| `poc_documentation.md` | Short Round-1 PoC note (frozen) + one line how the MVP grows from it |

Setup: copy `.env.example` to `.env` and add your keys. Never commit `.env`.

## MVP quick start (Python 3.11+ and Node 18+)

```bash
pip install -r requirements.txt
python n8n/build_workflow.py
python n8n/run_copilot.py
# optional Fall B:
python n8n/run_copilot.py --fall n8n/knowledge/projektwissen/fall_b_faserkreis.json
node n8n/test_akzeptanz.js
```

Then import `n8n/workflow.json` into n8n, select your OpenAI credential in **all six** AI nodes, and run the form. Without n8n: open `n8n/demo/ergebnis.html`.

**Round 2:** put client answers in the form field `antworten_runde2` (or fixture JSON) and re-run; answers become document `N2` and may close `[OFFEN]` slots.
