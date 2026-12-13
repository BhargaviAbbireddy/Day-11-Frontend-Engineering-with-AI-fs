# Day 11 Knowledge Check (`FS03`) — Answers & Codebase Evidence

## Question 1
**Q:** Why should a form validate on the client AND the server?

**Answer:**
- **Client-side validation** gives immediate, accessible user feedback (UX) before a network round-trip — e.g., inline hints when a ticket title is under 3 characters or a required field is blank.
- **Server-side validation** enforces data integrity, schema constraints, and security — client JavaScript can always be bypassed via `curl`, Postman, DevTools, or modified requests.
- **Evidence in Repo:**
  - Client: `02_ticket_frontend_lab/src/components/tickets/CreateTicketForm.tsx` validates `title` (3–150 chars), `description` (5–4000 chars), `category` (2–60 chars), and `reporter_id` before submit, using `aria-invalid` and `aria-describedby`.
  - Server: `00_backend_day10_cors/02_ticket_api_lab/app/schemas.py` (`TicketCreate`) enforces identical Pydantic v2 rules and returns RFC 9457 `422 Unprocessable Entity` Problem Details, which the frontend parses and displays per field.

---

## Question 2
**Q:** AI generated a 600-line component. What do you do?

**Answer:**
- Reject keeping a monolithic 600-line file and **split it into smaller, single-responsibility components, custom hooks, API clients, and type definitions**.
- Separate data-fetching/state logic into custom hooks (`src/hooks/useTickets.ts`, `src/hooks/useTicketDetail.ts`), HTTP/error handling into `src/api/`, reusable UI primitives into `src/components/common/`, and focused views into `src/components/tickets/` (`TicketFilters`, `TicketList`, `TicketCard`, `CreateTicketForm`, `TicketDetailPanel`, `CommentForm`).
- Enforce component boundaries automatically using `.cursor/rules/frontend-architecture.mdc` (`<= 160` lines per component).

---

## Question 3
**Q:** Where should API base URLs live?

**Answer:**
- **Environment configuration** (`.env`, `.env.example`, and platform environment variables via `import.meta.env.VITE_API_BASE_URL` / `import.meta.env.VITE_TASKS_API_URL`), **never hardcoded** across components or hooks.
- This allows seamless switching between local dev, staging, and production without code edits and avoids exposing internal/staging endpoints in component logic.
- **Evidence in Repo:** `01_react_tasks_practice/src/api/tasksApi.ts` and `02_ticket_frontend_lab/src/api/client.ts` read their base URLs from `import.meta.env` with `.env.example` committed.

---

## Question 4
**Q:** Name one accessibility check for buttons.

**Answer:**
- Every button must have an **accessible name/label** (visible text or `aria-label` for icon-only actions), be **keyboard operable** (`<button type="button">` or `<button type="submit">`, reachable via `Tab` and activated with `Enter`/`Space`, never clickable `<div>`s), and display a **visible focus indicator** (`:focus-visible` outline).
- **Evidence in Repo:** All action controls in `01_react_tasks_practice` and `02_ticket_frontend_lab` use native `<button>` elements with explicit `type`, descriptive labels, `aria-pressed` on filter toggles, and `:focus-visible` outlines verified by Lighthouse accessibility (`>= 90`).
