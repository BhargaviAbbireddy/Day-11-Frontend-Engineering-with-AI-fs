# Day 11 — Frontend Engineering with AI (`FS03`)

**Repository:** https://github.com/BhargaviAbbireddy/Day-11-Frontend-Engineering-with-AI-fs

Complete Day 11 hands-on deliverables mapped directly to the FullStack AI curriculum (`Rows 108–113`):

## Folder Guide
| Folder / File | Curriculum Coverage | What It Contains |
|---|---|---|
| `00_backend_day10_cors/` | Row 110 & Row 112 prerequisite | Day 10 FastAPI `01_tasks_api_practice` (`:8001`) and `02_ticket_api_lab` (`:8000`) updated with `CORSMiddleware` for `http://localhost:5173` and `http://localhost:5174`. |
| `01_react_tasks_practice/` | Rows 109, 110, 111 | React 19 + Vite + TypeScript practice app: state/props/list-key fundamentals (`StateCounterDemo`, `TaskAddForm`, `TaskList`), FastAPI `/tasks` `useEffect` integration with Loading/Empty/Error states, and AI-reviewed `TaskCard` & `TaskFilterBar`. |
| `02_ticket_frontend_lab/` | Row 112 (Main Lab) | Production-structured Support Ticket UI connected to Day 10 Ticket API: Ticket List with filters & pagination, validated Create Ticket Form, Ticket Detail with comments & status transitions, Vitest + RTL tests, and Lighthouse accessibility >= 90. |
| `03_quiz_and_review/` | Rows 111 & 113 | AI UI Component Review Checklist (`>= 3` improvements justified) and Day 11 Knowledge Check Q&A mapped to codebase evidence. |
| `.cursor/rules/frontend-architecture.mdc` | Row 112 Rules File | Enforced React folder structure (`api/`, `hooks/`, `types/`, `components/`), component size, and accessibility standards. |
| `AGENTS.md` | Repo Context | Concise AI instructions, commands, and conventions. |
| `Day11_Frontend_Engineering_Evidence_Report.docx` | Evidence Document | Word report with walkthroughs, architecture & review tables, Knowledge Check, and `{{IMAGE_SLOT:SCREENSHOT_N}}` placeholders for Codex / manual verification screenshots. |
| `scripts/` | Automation & Packaging | `generate_evidence_docx.py`, `insert_screenshots.py`, `capture_evidence.py`, and `build_zip.py`. |

## Quick Verification Commands (PowerShell)

### 1. Start Day 10 CORS-Enabled Backends
```powershell
# Terminal 1 — Tasks API (port 8001)
cd 00_backend_day10_cors\01_tasks_api_practice
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8001

# Terminal 2 — Ticket API (port 8000)
cd 00_backend_day10_cors\02_ticket_api_lab
uv sync
uv run alembic upgrade head
uv run python -m app.seed
uv run uvicorn app.main:app --reload --port 8000
```

### 2. Run Day 11 Tasks Practice Frontend (Rows 109–111)
```powershell
cd 01_react_tasks_practice
npm install
npm test
npm run build
npm run dev -- --port 5173
```

### 3. Run Day 11 Ticket Frontend Lab (Row 112)
```powershell
cd 02_ticket_frontend_lab
npm install
npm test
npm run build
npm run dev -- --port 5174
```
