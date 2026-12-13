"""Generate Day11_Frontend_Engineering_Evidence_Report.pdf matching Day 9/10 styling.

Renders crisp HTML + all 8 embedded PNG screenshots via Playwright Chromium into Letter PDF
with 1pt #1D426A page borders and running footer `Day 11 • FS03 | <page>`.

Usage:
    python scripts/generate_day11_pdf.py
"""

from __future__ import annotations

import base64
from io import BytesIO
from pathlib import Path
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject

ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS = ROOT / "screenshots"
OUTPUT_PDF = ROOT / "Day11_Frontend_Engineering_Evidence_Report.pdf"


def img_data_uri(filename: str) -> str:
    path = SCREENSHOTS / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing screenshot: {path}")
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def build_html() -> str:
    fig1 = img_data_uri("screenshot_1_react_fundamentals.png")
    fig2 = img_data_uri("screenshot_2_tasks_api_connected.png")
    fig3 = img_data_uri("screenshot_3_tasks_loading_empty_error.png")
    fig4 = img_data_uri("screenshot_4_ticket_list_filters.png")
    fig5 = img_data_uri("screenshot_5_ticket_create_validation.png")
    fig6 = img_data_uri("screenshot_6_ticket_detail_comments.png")
    fig7 = img_data_uri("screenshot_7_lighthouse_accessibility.png")
    fig8 = img_data_uri("screenshot_8_tests_and_build.png")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Day 11 – Frontend Engineering with AI</title>
<style>
  @page {{ size: letter; margin: 0.72in 0.78in 0.86in 0.78in; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: Calibri, "Segoe UI", Arial, sans-serif; font-size: 10pt; line-height: 1.38; color: #1A202C; margin: 0; }}
  h1.doc-title {{ font-size: 22pt; font-weight: 400; color: #1D426A; margin: 0 0 8pt 0; padding-bottom: 8pt; border-bottom: 1.2pt solid #1D426A; }}
  .meta-block {{ margin: 8pt 0 12pt 0; font-size: 10pt; line-height: 1.42; }}
  h2 {{ font-size: 12pt; font-weight: 700; color: #1D426A; margin: 12pt 0 4pt 0; break-after: avoid; }}
  h3 {{ font-size: 10.6pt; font-weight: 700; color: #1D426A; margin: 9pt 0 3pt 0; break-after: avoid; }}
  p {{ margin: 0 0 5.5pt 0; }}
  ul {{ margin: 3pt 0 6pt 16pt; padding: 0; }}
  li {{ margin-bottom: 2pt; }}
  pre.code {{ font-family: Consolas, "Courier New", monospace; font-size: 8.4pt; line-height: 1.25; color: #111827; margin: 4pt 0 6pt 0; white-space: pre-wrap; word-break: break-word; break-inside: avoid; }}
  table {{ width: 100%; border-collapse: collapse; margin: 5pt 0 8pt 0; font-size: 9.1pt; break-inside: avoid; }}
  th {{ text-align: left; font-weight: 700; color: #1D426A; background: #FFFFFF; border-top: 1pt solid #1D426A; border-bottom: 1pt solid #1D426A; padding: 4pt 6pt; }}
  td {{ padding: 4pt 6pt; vertical-align: top; }}
  tbody tr:nth-child(odd) td {{ background: #DCE6F2; }}
  tbody tr:nth-child(even) td {{ background: #FFFFFF; }}
  tbody tr:last-child td {{ border-bottom: 1pt solid #1D426A; }}
  figure {{ margin: 6pt 0 8pt 0; break-inside: avoid; }}
  figure img {{ width: 100%; max-height: 4.5in; object-fit: contain; display: block; border: 0.6pt solid #CBD5E1; }}
  figcaption {{ font-style: italic; font-size: 9pt; color: #334155; margin-top: 3pt; }}
  .qa-q {{ font-weight: 700; color: #1D426A; margin-top: 5pt; }}
</style>
</head>
<body>
<h1 class="doc-title">Day 11 – Frontend Engineering with AI</h1>
<div class="meta-block">
  FS03<br/>
  Week 3 • Full Stack specialization<br/>
  Repository: <a href="https://github.com/BhargaviAbbireddy/Day-11-Frontend-Engineering-with-AI-fs" style="color:#0F5298;">https://github.com/BhargaviAbbireddy/Day-11-Frontend-Engineering-with-AI-fs</a>
</div>

<h2>1. My learning objective</h2>
<p>My goal for Day 11 was to build modular React 19 + TypeScript components using JSX, props, state, and stable list keys (without direct DOM manipulation), connect React UIs to our Day 10 FastAPI backends with CORSMiddleware enabled and explicit Loading, Empty, and Error states, review AI-generated components for accessibility and maintainability, and deliver a full Support Ticket Frontend Lab validated with Vitest + React Testing Library and Chrome Lighthouse Accessibility (&gt;= 90).</p>

<h2>2. Day 11 scope and deliverable summary</h2>
<table>
  <thead><tr><th>Activity / Lab</th><th>Scope &amp; Implementation</th><th>Verification Status</th></tr></thead>
  <tbody>
    <tr><td>Row 109 • React Fundamentals</td><td>StateCounterDemo + PracticeList with props, useState, and stable keys</td><td>Zero DOM APIs; RTL tests pass</td></tr>
    <tr><td>Row 110 • React + FastAPI /tasks</td><td>useEffect fetch, POST /tasks, CORSMiddleware (:5173/:5174), Loading/Empty/Error</td><td>All 3 async states verified</td></tr>
    <tr><td>Row 111 • AI UI &amp; Review</td><td>AI-generated TaskCard &amp; TaskFilterBar reviewed and refactored</td><td>5 concrete a11y/perf improvements</td></tr>
    <tr><td>Row 112 • Ticket Frontend Lab</td><td>Ticket queue + filters + pagination, validated create form, detail + comments + status</td><td>Vitest 3/3; Lighthouse a11y 100/100</td></tr>
    <tr><td>Row 113 • Knowledge Check</td><td>Client+server validation, splitting 600-line AI components, env URLs, button a11y</td><td>4/4 core questions answered</td></tr>
  </tbody>
</table>

<h2>3. Video learning notes</h2>
<h3>Video 1 – React 19 Crash Course for Beginners 2026 (Learn in 90 Minutes)</h3>
<p>First 35 min | https://www.youtube.com/watch?v=tqjJrXd27m4<br/>React composes declarative UI from typed components accepting read-only props and reactive state via useState(). Mapped collections require stable unique key props so React reconciles items accurately without direct DOM APIs.</p>
<h3>Video 2 – Connecting a React Frontend to FastAPI</h3>
<p>Corey Schafer | 04:28:18–04:56:21 (29 min) | https://www.youtube.com/watch?v=iukOehU5aF4<br/>Browser apps communicate with FastAPI via fetch() JSON payloads, requiring CORSMiddleware on the backend for the Vite dev origin (http://localhost:5173) and explicit UI states for loading, empty results, and network/API errors.</p>
<h3>Video 3 – AI-Assisted UI Generation and Component Review</h3>
<p>Vibe Coding with Naman | Cursor 2.0 Full-Stack App Build (19 min) | https://www.youtube.com/watch?v=eQD5NncxXgE<br/>AI agents accelerate UI scaffolding, but developers must inspect generated markup for accessible labels, keyboard focus indicators, color contrast, unnecessary re-renders, and oversized single-file components.</p>

<h2>4. React Fundamentals &amp; FastAPI /tasks Practice (Rows 109–111)</h2>
<p>In 01_react_tasks_practice/, StateCounterDemo demonstrates controlled useState counters and a props-driven keyed checklist. useTasks loads /tasks and /categories from VITE_TASKS_API_URL inside useEffect with AbortController cleanup and transitions cleanly across Loading, Ready/Empty, and Error states.</p>
<pre class="code">// Row 109: Props-driven list with stable entity keys (StateCounterDemo.tsx)
{{items.map((item) =&gt; (
  &lt;li key={{item.id}} className="practice-item"&gt;
    &lt;label htmlFor={{`practice-${{item.id}}`}} className="checkbox-label"&gt;
      &lt;input id={{`practice-${{item.id}}`}} type="checkbox" checked={{item.done}} onChange={{() =&gt; onToggle(item.id)}} /&gt;
      &lt;span&gt;{{item.label}}&lt;/span&gt;
    &lt;/label&gt;
  &lt;/li&gt;
))}}</pre>
<pre class="code"># Row 110: Backend CORS configuration added in 00_backend_day10_cors/*/app/main.py
DEFAULT_CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174"]
app.add_middleware(CORSMiddleware, allow_origins=_allowed_origins(), allow_credentials=True, allow_methods=["*"], allow_headers=["*"])</pre>
<figure><img src="{fig1}" alt="Figure 1"/><figcaption>Figure 1. Row 109 React 19 fundamentals: interactive counter and props-driven keyed checklist with zero direct DOM manipulation.</figcaption></figure>
<figure><img src="{fig2}" alt="Figure 2"/><figcaption>Figure 2. Rows 110–111: /tasks UI connected to FastAPI with CORSMiddleware, live POST /tasks, reviewed TaskCard, and TaskFilterBar.</figcaption></figure>
<figure><img src="{fig3}" alt="Figure 3"/><figcaption>Figure 3. Row 110 verification: Empty state (0 matching tasks) and Error state + Retry button when API is down.</figcaption></figure>

<h3>AI UI prompt &amp; component review improvements (Row 111)</h3>
<table>
  <thead><tr><th>Review Dimension</th><th>Issue in Initial AI Draft</th><th>Improvement Applied &amp; Justification</th></tr></thead>
  <tbody>
    <tr><td>Accessibility Labels &amp; Focus</td><td>Controls lacked &lt;label htmlFor&gt;; delete used raw 'x'; focus ring removed</td><td>Added explicit &lt;label htmlFor&gt;, aria-label on delete buttons, aria-pressed tabs, and :focus-visible outline</td></tr>
    <tr><td>Component Modularity</td><td>Single ~260-line App.tsx mixed fetch(), filters, form, and card markup</td><td>Split into tasksApi.ts, useTasks.ts, TasksWorkspace, TaskAddForm, TaskFilterBar, TaskCard, TaskList</td></tr>
    <tr><td>Re-Renders &amp; List Keys</td><td>Parent recreated callbacks/counts on every keystroke; draft used index keys</td><td>Wrapped TaskCard in React.memo, used useCallback/useMemo, and enforced stable key={{task.id}}</td></tr>
    <tr><td>Contrast &amp; Async States</td><td>Light-gray badge contrast (~2.3:1) and silent console errors on failed fetch</td><td>Raised contrast &gt;= 4.5:1 (WCAG AA) and added Loading, Empty, and Error + Retry banner</td></tr>
    <tr><td>Env Config &amp; DOM Hygiene</td><td>Hardcoded http://localhost:8001 and used document.getElementById().focus()</td><td>Centralized VITE_TASKS_API_URL in .env.example and replaced DOM lookup with React useRef</td></tr>
  </tbody>
</table>

<h2>5. Lab: Support Ticket Frontend connected to Day 10 API (Row 112)</h2>
<p>In 02_ticket_frontend_lab/, I implemented the complete Support Ticket UI connected to the Day 10 Ticket API (00_backend_day10_cors/02_ticket_api_lab on port 8000), enforcing folder structure, component size (&lt;= 150 lines), and accessibility via .cursor/rules/frontend-architecture.mdc.</p>
<h3>Rules file, AI implementation plan &amp; prompt</h3>
<pre class="code"># .cursor/rules/frontend-architecture.mdc (enforced rules)
- Separate src/types/, src/api/, src/hooks/, src/utils/, src/components/{{common,tickets}}/, src/pages/.
- Keep every component &lt;= 150 lines; zero direct DOM manipulation; stable entity key props.
- Read API base URL from import.meta.env.VITE_API_BASE_URL; handle Loading / Empty / Error + ProblemDetail.
- Semantic HTML landmarks, &lt;label htmlFor&gt;, :focus-visible outlines, WCAG AA &gt;= 4.5:1 contrast (Lighthouse &gt;= 90).</pre>
<ul>
  <li>Define TypeScript schemas &amp; ALLOWED_STATUS_TRANSITIONS matching Day 10 SQLAlchemy/Pydantic contracts (src/types/ticket.ts).</li>
  <li>Implement typed fetch client parsing RFC 9457 ProblemDetail 422 field errors &amp; 409 conflicts (src/api/client.ts, tickets.ts, users.ts).</li>
  <li>Build isolated hooks (useTickets, useTicketDetail, useUsers, useCreateTicketForm) with AbortController cleanup.</li>
  <li>Implement 3 modular screens: Ticket Queue with Filters &amp; Pagination, Validated Create Ticket Form, and Ticket Detail with Status Transitions &amp; Comments.</li>
</ul>
<p>AI prompt: "Build a React 19 + Vite + TypeScript Support Ticket Desk against the Day 10 Ticket API following .cursor/rules/frontend-architecture.mdc. Include Ticket List with status/priority/category/search filters and pagination, Create Ticket form with client + server 422 validation, Ticket Detail with comments and status transitions (409 handling), and WCAG AA accessibility targeting Lighthouse &gt;= 90."</p>
<h3>Modular component architecture &amp; screen coverage</h3>
<table>
  <thead><tr><th>Layer / Module</th><th>Key Files &amp; Line Counts</th><th>Responsibility &amp; API Integration</th></tr></thead>
  <tbody>
    <tr><td>Types &amp; Validation</td><td>types/ticket.ts, utils/ticketValidation.ts</td><td>Domain interfaces, ALLOWED_STATUS_TRANSITIONS, client validation helpers</td></tr>
    <tr><td>API &amp; Hooks</td><td>api/{{client,tickets,users}}.ts; hooks/{{useTickets,useTicketDetail,useUsers,useCreateTicketForm}}.ts</td><td>VITE_API_BASE_URL requests, RFC 9457 ProblemDetail parsing, async state + AbortController</td></tr>
    <tr><td>Common Primitives</td><td>DashboardHeader (52L), AlertBanner (34L), StatusBadge (20L), PriorityBadge (20L), PaginationControls (46L), LoadingSkeleton (20L), EmptyState (25L)</td><td>WCAG AA status/priority badges, aria-live error/success banners, accessible pagination</td></tr>
    <tr><td>Ticket Screens</td><td>TicketsDashboardPage (145L), TicketFilters (114L), TicketList (42L), TicketCard (54L), CreateTicketForm (112L), TicketSelectFields (115L), TicketDetailPanel (132L), StatusTransitionControl (102L), CommentList (32L), CommentForm (82L)</td><td>GET /tickets (filters + page), POST /tickets (422 mapping), GET/PATCH /tickets/{{id}} (409 guard), POST /tickets/{{id}}/comments</td></tr>
  </tbody>
</table>
<figure><img src="{fig4}" alt="Figure 4"/><figcaption>Figure 4. Row 112 Ticket List screen with status, priority, category, and search filters plus server pagination.</figcaption></figure>
<figure><img src="{fig5}" alt="Figure 5"/><figcaption>Figure 5. Row 112 Create Ticket form displaying accessible client-side validation and FastAPI 422 Problem Details handling.</figcaption></figure>
<figure><img src="{fig6}" alt="Figure 6"/><figcaption>Figure 6. Row 112 Ticket Detail screen showing reporter/assignee metadata, status workflow update, and live comments.</figcaption></figure>
<pre class="code"># Reviewer quickstart (PowerShell)
git clone https://github.com/BhargaviAbbireddy/Day-11-Frontend-Engineering-with-AI-fs.git
cd Day-11-Frontend-Engineering-with-AI-fs
cd 00_backend_day10_cors\\01_tasks_api_practice; uv sync; uv run alembic upgrade head; uv run python -m app.seed; uv run uvicorn app.main:app --port 8001
cd 00_backend_day10_cors\\02_ticket_api_lab; uv sync; uv run alembic upgrade head; uv run python -m app.seed; uv run uvicorn app.main:app --port 8000
cd 01_react_tasks_practice; npm.cmd install; npm.cmd test; npm.cmd run build; npm.cmd run dev -- --port 5173
cd 02_ticket_frontend_lab; npm.cmd install; npm.cmd test; npm.cmd run build; npm.cmd run dev -- --port 5174</pre>

<h2>6. Accessibility audit (Lighthouse), automated testing &amp; review log</h2>
<table>
  <thead><tr><th>Suite / Audit</th><th>Verified Scope</th><th>Result</th></tr></thead>
  <tbody>
    <tr><td>00_backend_day10_cors/01_tasks_api_practice (pytest)</td><td>/health, CRUD + join, 404/409/422 Problem Details, CORS :5173</td><td>4/4 passed</td></tr>
    <tr><td>00_backend_day10_cors/02_ticket_api_lab (pytest)</td><td>OpenAPI parity, CRUD + cascade, seed/pagination/filters, SQLi, CORS :5173/:5174</td><td>5/5 passed</td></tr>
    <tr><td>01_react_tasks_practice (Vitest + tsc + Vite build)</td><td>StateCounterDemo keys, /tasks useEffect, filtering, network/simulated error state</td><td>3/3 passed; build clean</td></tr>
    <tr><td>02_ticket_frontend_lab (Vitest + tsc + Vite build)</td><td>Ticket queue + detail + comments, 409 conflict, client + 422 validation, empty/error states</td><td>3/3 passed; build clean</td></tr>
    <tr><td>Chrome Lighthouse Accessibility Audit (:5174)</td><td>Landmarks, heading order, labels, button names, focus rings, contrast &gt;= 4.5:1</td><td>100/100 (&gt;= 90 pass)</td></tr>
  </tbody>
</table>
<figure><img src="{fig7}" alt="Figure 7"/><figcaption>Figure 7. Chrome Lighthouse Accessibility report for 02_ticket_frontend_lab achieving 100/100 Accessibility score.</figcaption></figure>
<figure><img src="{fig8}" alt="Figure 8"/><figcaption>Figure 8. Automated test and build verification: pytest (CORS backends), Vitest + RTL suites, and tsc + Vite builds.</figcaption></figure>

<h3>AI edge-case, accessibility &amp; security review log</h3>
<table>
  <thead><tr><th>Check / Risk Area</th><th>Decision &amp; Evidence</th></tr></thead>
  <tbody>
    <tr><td>No direct DOM manipulation</td><td>Accepted: Zero document.getElementById/innerHTML/querySelector calls in components; React state, props, and useRef used throughout.</td></tr>
    <tr><td>Component size &amp; separation</td><td>Accepted: Refactored oversized drafts into &lt;= 145-line modules split cleanly across api/, hooks/, utils/, types/, and components/.</td></tr>
    <tr><td>Environment-configured URLs</td><td>Accepted: Both frontends read import.meta.env.VITE_* with .env.example files committed; zero hardcoded URLs in components.</td></tr>
    <tr><td>Detail reload race condition</td><td>Fixed: Changed TicketDetailPanel loading guard to `loading &amp;&amp; !detail` so background reloads after comment/status updates never unmount active controls.</td></tr>
    <tr><td>Client + server validation &amp; 409</td><td>Accepted: Forms validate client-side for UX AND surface FastAPI RFC 9457 422 field errors and 409 Invalid Status Transition alerts.</td></tr>
  </tbody>
</table>

<h2>7. Day 11 Knowledge check (Row 113)</h2>
<div class="qa-q">Q1. Why should a form validate on the client AND the server?</div>
<div>Client validation provides instant UX feedback before a network request, while server validation protects data integrity and security because client-side checks can always be bypassed.</div>
<div class="qa-q">Q2. AI generated a 600-line component. What do you do?</div>
<div>Split it into focused single-responsibility components, custom hooks (useTickets/useTasks), typed API clients, and reusable UI primitives enforced by .cursor/rules/frontend-architecture.mdc.</div>
<div class="qa-q">Q3. Where should API base URLs live?</div>
<div>In environment configuration (.env / .env.example via import.meta.env.VITE_API_BASE_URL), never hardcoded inside components.</div>
<div class="qa-q">Q4. Name one accessibility check for buttons.</div>
<div>Verify every button has a clear accessible name (text or aria-label), is keyboard-operable using native &lt;button&gt;, and displays a visible :focus-visible outline.</div>
<p style="margin-top:7pt;"><strong>My takeaway:</strong> Combining repository-level rules files, modular React + TypeScript architecture, RFC 9457 error handling, automated RTL tests, and Lighthouse accessibility audits turns AI-generated UI scaffolding into reliable, accessible production code.</p>
</body>
</html>
"""


def _apply_page_border(pdf_path: Path) -> None:
    overlay_writer = PdfWriter()
    overlay_page = overlay_writer.add_blank_page(width=612, height=792)
    stream = DecodedStreamObject()
    stream.set_data(b"q\n0.114 0.259 0.416 RG\n1.0 w\n34 24 544 738 re\nS\nQ\n")
    overlay_page[NameObject("/Contents")] = overlay_writer._add_object(stream)

    buf = BytesIO()
    overlay_writer.write(buf)
    buf.seek(0)
    border_page = PdfReader(buf).pages[0]

    writer = PdfWriter(clone_from=str(pdf_path))
    for page in writer.pages:
        page.merge_page(border_page)

    with open(pdf_path, "wb") as f:
        writer.write(f)


def main() -> None:
    html = build_html()
    footer_html = (
        '<div style="font-family: Calibri, Arial, sans-serif; font-size: 9pt; color: #1A202C; '
        'width: 100%; padding-left: 0.78in; padding-bottom: 0.34in;">'
        'Day 11 &bull; FS03 &nbsp;|&nbsp; <span class="pageNumber"></span>'
        "</div>"
    )
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.set_content(html, wait_until="load")
        page.pdf(
            path=str(OUTPUT_PDF),
            format="Letter",
            print_background=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=footer_html,
            margin={
                "top": "0.72in",
                "right": "0.78in",
                "bottom": "0.86in",
                "left": "0.78in",
            },
        )
        browser.close()
    _apply_page_border(OUTPUT_PDF)
    print(f"Generated PDF: {OUTPUT_PDF}")


if __name__ == "__main__":
    main()
