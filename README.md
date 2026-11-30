# Glasbox — a transparent funding copilot (Capstone Round 1)

AI consulting pitch for "Chleo", CEO of a ~100-person innovation & funding consultancy (fictional, modelled on the public profile of the segment).

| Folder | What is there |
|---|---|
| `research/` | Sector research, opportunities & risks, use cases |
| `data/` | Public datasets (sources + licences in `sector_research.md`) and synthetic data (labelled) |
| `dashboard/` | Tableau dashboard + documentation |
| `n8n/` | **PoC v4: ZIM application copilot.** Central ZIM knowledge base (`n8n/knowledge/program/`) + 4 AI agents (analyst/gap analysis → writer → reviewer → editor) + code evidence check → Word draft in the consultancy template, fundability assessment, technical assessment, prioritised client questions, points for human judgement. Demo: `n8n/demo/ergebnis.html`, `n8n/demo/Antragsentwurf_Demo.docx`. See `n8n/workflow_documentation.md` |
| `langsmith/` | Monitoring: trace tree per AI role, metrics measured by code, acceptance test "nothing invented". See `langsmith/README.md` |
| `archive/` | Earlier PoC versions: v1 gap check, full version with a second round |
| `cost_estimation/` | Cost analysis and timeline |
| `feedback/` | Round 1 decision (keep / change) |

Setup: copy `.env.example` to `.env` and add your keys. Never commit `.env`.

POC quick start (Python 3.11+ and Node 18+):
```bash
pip install -r requirements.txt
python n8n/build_workflow.py && python n8n/run_copilot.py && node n8n/test_akzeptanz.js
```
Then import `n8n/workflow.json` into n8n, select your own OpenAI credential in both AI nodes, and click "Test workflow". Without n8n: open `n8n/demo/ergebnis.html`.
