# AGENTS.md — Day 11 Frontend Engineering with AI (FS03)

## Project Overview
- `00_backend_day10_cors/` — Day 10 FastAPI backends (`01_tasks_api_practice` on `:8001`, `02_ticket_api_lab` on `:8000`) with `CORSMiddleware` enabled for `http://localhost:5173` and `http://localhost:5174`.
- `01_react_tasks_practice/` — React 19 + Vite + TypeScript practice app (Rows 109–111: props/state/keys, `/tasks` `useEffect` fetch + loading/empty/error states, AI `TaskCard` & `TaskFilterBar` + accessibility review).
- `02_ticket_frontend_lab/` — Support Ticket UI (Row 112: ticket list + filters + pagination, validated create form, ticket detail + comments + status change, Lighthouse a11y >= 90).
- `03_quiz_and_review/` — Day 11 Knowledge Check answers & AI UI review checklist.

## Commands (PowerShell)
- Backend (`00_backend_day10_cors/02_ticket_api_lab`): `uv sync; uv run alembic upgrade head; uv run python -m app.seed; uv run uvicorn app.main:app --port 8000`
- Tasks Backend (`00_backend_day10_cors/01_tasks_api_practice`): `uv sync; uv run alembic upgrade head; uv run uvicorn app.main:app --port 8001`
- Frontend Practice (`01_react_tasks_practice`): `npm install; npm run dev -- --port 5173` | `npm test` | `npm run build`
- Ticket Lab (`02_ticket_frontend_lab`): `npm install; npm run dev -- --port 5174` | `npm test` | `npm run build`

## Engineering & Accessibility Rules
- Follow `.cursor/rules/frontend-architecture.mdc`: keep components modular (`<= 150` lines), separate `api/`, `hooks/`, `types/`, and `components/`.
- Never manipulate the DOM directly (`document.getElementById`, `innerHTML`, etc.); always use React state, props, and stable list `key`s.
- Never hardcode API base URLs; read from `import.meta.env.VITE_API_BASE_URL` (with `.env.example` committed).
- Every form must validate client-side AND surface server RFC 9457 `422` / `409` Problem Details errors cleanly.
- Accessibility: semantic landmarks, `<label htmlFor>` on all controls, keyboard-operable buttons with visible focus, contrast >= 4.5:1, Lighthouse a11y >= 90.
