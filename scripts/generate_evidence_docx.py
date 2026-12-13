"""Generate Day11_Frontend_Engineering_Evidence_Report.docx for Day 11 (FS03).

Follows the Day 9 & Day 10 visual standard: Navy (#1D426A) headings, page borders,
footer `Day 11 • FS03 | <page>`, ice-blue (#DCE6F2) tables, Consolas code blocks,
and {{IMAGE_SLOT:SCREENSHOT_N}} markers ready for scripts/insert_screenshots.py.

Run:
    uv run --offline --with python-docx python scripts/generate_evidence_docx.py
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "Day11_Frontend_Engineering_Evidence_Report.docx"

NAVY_HEX = "1D426A"
NAVY_RGB = RGBColor(0x1D, 0x42, 0x6A)
ICE_BLUE_HEX = "DCE6F2"


def _set_cell_shading(cell, fill_hex: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tc_pr.append(shd)


def _set_cell_borders(
    cell,
    *,
    top: str | None = None,
    bottom: str | None = None,
    sz: str = "6",
) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for side, color in (("top", top), ("bottom", bottom), ("left", None), ("right", None)):
        el = OxmlElement(f"w:{side}")
        if color:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), sz)
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        else:
            el.set(qn("w:val"), "none")
        borders.append(el)
    tc_pr.append(borders)


def _set_cell_margins(
    cell, top: int = 55, bottom: int = 55, left: int = 85, right: int = 85
) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def _add_bottom_rule(paragraph, color_hex: str = NAVY_HEX, sz: str = "12") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "6")
    bottom.set(qn("w:color"), color_hex)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def _add_page_border(section, color_hex: str = NAVY_HEX) -> None:
    sect_pr = section._sectPr
    pg_borders = OxmlElement("w:pgBorders")
    pg_borders.set(qn("w:offsetFrom"), "page")
    for side in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "8")
        el.set(qn("w:space"), "24")
        el.set(qn("w:color"), color_hex)
        pg_borders.append(el)
    sect_pr.append(pg_borders)


def _add_footer_with_page_number(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r1 = p.add_run("Day 11 \u2022 FS03  |  ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(9)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    r_pg = p.add_run()
    r_pg.font.name = "Calibri"
    r_pg.font.size = Pt(9)
    r_pg._r.append(fld_begin)
    r_pg._r.append(instr)
    r_pg._r.append(fld_sep)
    r_pg._r.append(fld_end)


def _add_heading(doc: Document, text: str, level: int = 2) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11 if level == 2 else 8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(12 if level == 2 else 10.6)
    run.font.color.rgb = NAVY_RGB


def _add_hyperlink(paragraph, url: str, text: str) -> None:
    part = paragraph.part
    r_id = part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    r_fonts = OxmlElement("w:rFonts")
    r_fonts.set(qn("w:ascii"), "Calibri")
    r_fonts.set(qn("w:hAnsi"), "Calibri")
    r_pr.append(r_fonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "20")
    r_pr.append(sz)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0F5298")
    r_pr.append(color)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    r_pr.append(u)
    new_run.append(r_pr)
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def _add_body(doc: Document, text: str, *, space_after: int = 5) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(10)


def _add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(10)


def _add_code(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    run = p.add_run(text.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)


def _add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for col_idx, header in enumerate(headers):
        cell = table.rows[0].cells[col_idx]
        _set_cell_shading(cell, "FFFFFF")
        _set_cell_borders(cell, top=NAVY_HEX, bottom=NAVY_HEX, sz="8")
        _set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(header)
        run.bold = True
        run.font.name = "Calibri"
        run.font.size = Pt(9.2)
        run.font.color.rgb = NAVY_RGB

    for row_idx, vals in enumerate(rows, start=1):
        bg = ICE_BLUE_HEX if row_idx % 2 == 1 else "FFFFFF"
        is_last = row_idx == len(rows)
        for col_idx, val in enumerate(vals):
            cell = table.rows[row_idx].cells[col_idx]
            _set_cell_shading(cell, bg)
            _set_cell_borders(cell, bottom=NAVY_HEX if is_last else None, sz="8")
            _set_cell_margins(cell)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(val)
            run.font.name = "Calibri"
            run.font.size = Pt(9.2)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(3)


def _add_screenshot_slot(doc: Document, slot_key: str, caption: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"{{{{IMAGE_SLOT:{slot_key}}}}}")
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)
    r.font.color.rgb = NAVY_RGB

    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(0)
    cap.paragraph_format.space_after = Pt(6)
    r_cap = cap.add_run(caption)
    r_cap.italic = True
    r_cap.font.name = "Calibri"
    r_cap.font.size = Pt(9)


def build_document() -> Document:
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10)

    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        section.top_margin = Inches(0.72)
        section.bottom_margin = Inches(0.86)
        section.left_margin = Inches(0.78)
        section.right_margin = Inches(0.78)
        _add_footer_with_page_number(section)
        _add_page_border(section)

    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after = Pt(8)
    _add_bottom_rule(title_p)
    t_run = title_p.add_run("Day 11 \u2013 Frontend Engineering with AI")
    t_run.font.name = "Calibri"
    t_run.font.size = Pt(22)
    t_run.font.color.rgb = NAVY_RGB

    meta_p = doc.add_paragraph()
    meta_p.paragraph_format.space_before = Pt(0)
    meta_p.paragraph_format.space_after = Pt(5)
    r_meta = meta_p.add_run("FS03\nWeek 3 \u2022 Full Stack specialization\nRepository: ")
    r_meta.font.name = "Calibri"
    r_meta.font.size = Pt(10)
    _add_hyperlink(
        meta_p,
        "https://github.com/BhargaviAbbireddy/Day-11-Frontend-Engineering-with-AI-fs",
        "https://github.com/BhargaviAbbireddy/Day-11-Frontend-Engineering-with-AI-fs",
    )

    _add_heading(doc, "1. My learning objective")
    _add_body(
        doc,
        "My goal for Day 11 was to build modular React 19 + TypeScript components using JSX, props, state, and stable list keys "
        "(without direct DOM manipulation), connect React UIs to our Day 10 FastAPI backends with CORSMiddleware enabled "
        "and explicit Loading, Empty, and Error states, review AI-generated components for accessibility and maintainability, "
        "and deliver a full Support Ticket Frontend Lab validated with Vitest + React Testing Library and Chrome Lighthouse Accessibility (>= 90).",
    )

    _add_heading(doc, "2. Day 11 scope and deliverable summary")
    _add_body(
        doc,
        "All Day 11 deliverables are organized into 00_backend_day10_cors/ (CORS-enabled FastAPI services), "
        "01_react_tasks_practice/ (Rows 109\u2013111), 02_ticket_frontend_lab/ (Row 112), and 03_quiz_and_review/ (Rows 111 & 113).",
    )
    _add_table(
        doc,
        ["Activity / Lab", "Scope & Implementation", "Verification Status"],
        [
            ["Row 109 \u2022 React Fundamentals", "StateCounterDemo + PracticeList with props, useState, and stable keys", "Zero DOM APIs; RTL tests pass"],
            ["Row 110 \u2022 React + FastAPI /tasks", "useEffect fetch, POST /tasks, CORSMiddleware (:5173/:5174), Loading/Empty/Error", "All 3 async states verified"],
            ["Row 111 \u2022 AI UI & Review", "AI-generated TaskCard & TaskFilterBar reviewed and refactored", "5 concrete a11y/perf improvements"],
            ["Row 112 \u2022 Ticket Frontend Lab", "Ticket queue + filters + pagination, validated create form, detail + comments + status", "Vitest 3/3; Lighthouse a11y >= 90"],
            ["Row 113 \u2022 Knowledge Check", "Client+server validation, splitting 600-line AI components, env URLs, button a11y", "4/4 core questions answered"],
        ],
    )

    _add_heading(doc, "3. Video learning notes")
    _add_body(doc, "Key concepts and takeaways from the three prescribed Day 11 lessons are recorded below.")
    _add_heading(doc, "Video 1 \u2013 React 19 Crash Course for Beginners 2026 (Learn in 90 Minutes)", level=3)
    _add_body(
        doc,
        "First 35 min | https://www.youtube.com/watch?v=tqjJrXd27m4\n"
        "React composes declarative UI from typed components accepting read-only props and reactive state via useState(). "
        "Mapped collections require stable unique key props so React reconciles items accurately without direct DOM APIs.",
    )
    _add_heading(doc, "Video 2 \u2013 Connecting a React Frontend to FastAPI", level=3)
    _add_body(
        doc,
        "Corey Schafer | Python FastAPI Tutorial: Full Course for Beginners | 04:28:18\u201304:56:21 (29 min)\n"
        "https://www.youtube.com/watch?v=iukOehU5aF4\n"
        "Browser apps communicate with FastAPI via fetch() JSON payloads, requiring CORSMiddleware on the backend for the "
        "Vite dev origin (http://localhost:5173) and explicit UI states for loading, empty results, and network/API errors.",
    )
    _add_heading(doc, "Video 3 \u2013 AI-Assisted UI Generation and Component Review", level=3)
    _add_body(
        doc,
        "Vibe Coding with Naman | Cursor 2.0 Full-Stack App Build with Composer 1, Parallel Agents, and Native Browser (19 min)\n"
        "https://www.youtube.com/watch?v=eQD5NncxXgE\n"
        "AI agents accelerate UI scaffolding, but developers must inspect generated markup for accessible labels, keyboard "
        "focus indicators, color contrast, unnecessary re-renders, and oversized single-file components.",
    )

    _add_heading(doc, "4. React Fundamentals & FastAPI /tasks Practice (Rows 109\u2013111)")
    _add_body(
        doc,
        "In 01_react_tasks_practice/, StateCounterDemo demonstrates controlled useState counters and a props-driven keyed "
        "checklist. useTasks loads /tasks and /categories from VITE_TASKS_API_URL inside useEffect with AbortController cleanup "
        "and transitions cleanly across Loading, Ready/Empty, and Error states when the FastAPI backend is stopped or simulated down.",
    )
    _add_code(
        doc,
        "// Row 109: Props-driven list with stable entity keys (StateCounterDemo.tsx)\n"
        "{items.map((item) => (\n"
        '  <li key={item.id} className="practice-item">\n'
        '    <label htmlFor={`practice-${item.id}`} className="checkbox-label">\n'
        '      <input id={`practice-${item.id}`} type="checkbox" checked={item.done} onChange={() => onToggle(item.id)} />\n'
        "      <span>{item.label}</span>\n"
        "    </label>\n"
        "  </li>\n"
        "))}",
    )
    _add_code(
        doc,
        "# Row 110: Backend CORS configuration added in 00_backend_day10_cors/*/app/main.py\n"
        'DEFAULT_CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174"]\n'
        "app.add_middleware(\n"
        "    CORSMiddleware, allow_origins=_allowed_origins(), allow_credentials=True,\n"
        '    allow_methods=["*"], allow_headers=["*"],\n'
        ")\n\n"
        "// Row 110: Environment-configured fetch with AbortController (src/api/tasksApi.ts & src/hooks/useTasks.ts)\n"
        'export const TASKS_API_BASE_URL = import.meta.env.VITE_TASKS_API_URL || "http://127.0.0.1:8001";\n'
        "useEffect(() => { const controller = new AbortController(); void loadAll(controller.signal); return () => controller.abort(); }, [loadAll]);",
    )
    _add_screenshot_slot(
        doc,
        "SCREENSHOT_1",
        "Figure 1. Row 109 React 19 fundamentals: interactive counter and props-driven keyed checklist with zero direct DOM manipulation.",
    )
    _add_screenshot_slot(
        doc,
        "SCREENSHOT_2",
        "Figure 2. Rows 110\u2013111: /tasks UI connected to FastAPI with CORSMiddleware, live POST /tasks, reviewed TaskCard, and TaskFilterBar.",
    )
    _add_screenshot_slot(
        doc,
        "SCREENSHOT_3",
        "Figure 3. Row 110 verification: Empty state (0 matching tasks) and Error state + Retry button when API is down.",
    )

    _add_heading(doc, "AI UI prompt & component review improvements (Row 111)", level=3)
    _add_body(
        doc,
        'AI UI prompt: "Generate a styled React TypeScript TaskCard and TaskFilterBar for our /tasks app supporting priority '
        'badges, completion toggle, delete action, and filtering by status/priority. Keep layout clean and responsive." '
        "After inspecting the rendered cards in browser DevTools / Select Element, I refactored spacing/flex wrapping and applied 5 concrete improvements:",
    )
    _add_table(
        doc,
        ["Review Dimension", "Issue in Initial AI Draft", "Improvement Applied & Justification"],
        [
            ["Accessibility Labels & Focus", "Search/filter controls lacked <label htmlFor>; delete used raw 'x'; focus ring removed", "Added explicit <label htmlFor>, aria-label on delete buttons, aria-pressed tabs, and :focus-visible outline"],
            ["Component Modularity", "Single ~260-line App.tsx mixed fetch(), filters, form, and card markup", "Split into src/api/tasksApi.ts, src/hooks/useTasks.ts, TasksWorkspace, TaskAddForm, TaskFilterBar, TaskCard, TaskList"],
            ["Re-Renders & List Keys", "Parent recreated callbacks/counts on every keystroke; draft fell back to index keys", "Wrapped TaskCard in React.memo, used useCallback/useMemo, and enforced stable key={task.id}"],
            ["Contrast & Async States", "Light-gray badge contrast (~2.3:1) and silent console errors on failed fetch", "Raised contrast >= 4.5:1 (WCAG AA) and added Loading, Empty, and Error + Retry banner"],
            ["Env Config & DOM Hygiene", "Hardcoded http://localhost:8001 and used document.getElementById().focus()", "Centralized VITE_TASKS_API_URL in .env.example and replaced DOM lookup with React useRef"],
        ],
    )

    _add_heading(doc, "5. Lab: Support Ticket Frontend connected to Day 10 API (Row 112)")
    _add_body(
        doc,
        "In 02_ticket_frontend_lab/, I implemented the complete Support Ticket UI connected to the Day 10 Ticket API "
        "(00_backend_day10_cors/02_ticket_api_lab on port 8000). Repository folder structure, file size bounds, and WCAG accessibility "
        "standards are enforced via .cursor/rules/frontend-architecture.mdc and AGENTS.md.",
    )

    _add_heading(doc, "Rules file, AI implementation plan & prompt", level=3)
    _add_code(
        doc,
        "# .cursor/rules/frontend-architecture.mdc (enforced rules)\n"
        "- Separate src/types/, src/api/, src/hooks/, src/utils/, src/components/{common,tickets}/, src/pages/.\n"
        "- Keep every component <= 150 lines; zero direct DOM manipulation; stable entity key props.\n"
        "- Read API base URL from import.meta.env.VITE_API_BASE_URL; handle Loading / Empty / Error + ProblemDetail.\n"
        "- Semantic HTML landmarks, <label htmlFor>, :focus-visible outlines, WCAG AA >= 4.5:1 contrast (Lighthouse >= 90).",
    )
    _add_bullet(doc, "Define TypeScript schemas & ALLOWED_STATUS_TRANSITIONS matching Day 10 SQLAlchemy/Pydantic contracts (src/types/ticket.ts).")
    _add_bullet(doc, "Implement typed fetch client parsing RFC 9457 ProblemDetail 422 field errors & 409 conflicts (src/api/client.ts, tickets.ts, users.ts).")
    _add_bullet(doc, "Build isolated hooks (useTickets, useTicketDetail, useUsers, useCreateTicketForm) with AbortController cleanup.")
    _add_bullet(doc, "Implement 3 modular screens: Ticket Queue with Filters & Pagination, Validated Create Ticket Form, and Ticket Detail with Status Transitions & Comments.")
    _add_body(
        doc,
        'AI prompt: "Build a React 19 + Vite + TypeScript Support Ticket Desk against the Day 10 Ticket API following '
        '.cursor/rules/frontend-architecture.mdc. Include Ticket List with status/priority/category/search filters and pagination, '
        'Create Ticket form with client + server 422 validation, Ticket Detail with comments and status transitions (409 handling), '
        'and WCAG AA accessibility targeting Lighthouse >= 90."',
    )

    _add_heading(doc, "Modular component architecture & screen coverage", level=3)
    _add_table(
        doc,
        ["Layer / Module", "Key Files & Line Counts", "Responsibility & API Integration"],
        [
            ["Types & Validation", "types/ticket.ts, utils/ticketValidation.ts", "Domain interfaces, ALLOWED_STATUS_TRANSITIONS, client validation helpers"],
            ["API & Hooks", "api/{client,tickets,users}.ts; hooks/{useTickets,useTicketDetail,useUsers,useCreateTicketForm}.ts", "VITE_API_BASE_URL requests, RFC 9457 ProblemDetail parsing, async state + AbortController"],
            ["Common Primitives", "DashboardHeader (52L), AlertBanner (34L), StatusBadge (20L), PriorityBadge (20L), PaginationControls (46L), LoadingSkeleton (20L), EmptyState (25L)", "WCAG AA status/priority badges, aria-live error/success banners, accessible pagination"],
            ["Ticket Screens", "TicketsDashboardPage (145L), TicketFilters (114L), TicketList (42L), TicketCard (54L), CreateTicketForm (112L), TicketSelectFields (115L), TicketDetailPanel (132L), StatusTransitionControl (102L), CommentList (32L), CommentForm (82L)", "GET /tickets (filters + page), POST /tickets (422 mapping), GET/PATCH /tickets/{id} (409 transition guard), POST /tickets/{id}/comments"],
        ],
    )

    _add_screenshot_slot(
        doc,
        "SCREENSHOT_4",
        "Figure 4. Row 112 Ticket List screen with status, priority, category, and search filters plus server pagination.",
    )
    _add_screenshot_slot(
        doc,
        "SCREENSHOT_5",
        "Figure 5. Row 112 Create Ticket form displaying accessible client-side validation and FastAPI 422 Problem Details handling.",
    )
    _add_screenshot_slot(
        doc,
        "SCREENSHOT_6",
        "Figure 6. Row 112 Ticket Detail screen showing reporter/assignee metadata, status workflow update, and live comments.",
    )

    _add_code(
        doc,
        "# Reviewer quickstart (PowerShell)\n"
        "git clone https://github.com/BhargaviAbbireddy/Day-11-Frontend-Engineering-with-AI-fs.git\n"
        "cd Day-11-Frontend-Engineering-with-AI-fs\n"
        "cd 00_backend_day10_cors\\01_tasks_api_practice; uv sync; uv run alembic upgrade head; uv run python -m app.seed; uv run uvicorn app.main:app --port 8001\n"
        "cd 00_backend_day10_cors\\02_ticket_api_lab; uv sync; uv run alembic upgrade head; uv run python -m app.seed; uv run uvicorn app.main:app --port 8000\n"
        "cd 01_react_tasks_practice; npm.cmd install; npm.cmd test; npm.cmd run build; npm.cmd run dev -- --port 5173\n"
        "cd 02_ticket_frontend_lab; npm.cmd install; npm.cmd test; npm.cmd run build; npm.cmd run dev -- --port 5174",
    )

    _add_heading(doc, "6. Accessibility audit (Lighthouse), automated testing & review log")
    _add_body(
        doc,
        "All backend CORS endpoints, React component suites (Vitest + React Testing Library), TypeScript builds, and Chrome "
        "Lighthouse Accessibility checks were executed against the completed codebase.",
    )
    _add_table(
        doc,
        ["Suite / Audit", "Verified Scope", "Result"],
        [
            ["00_backend_day10_cors/01_tasks_api_practice (pytest)", "/health, CRUD + join, 404/409/422 Problem Details, CORS :5173", "4/4 passed"],
            ["00_backend_day10_cors/02_ticket_api_lab (pytest)", "OpenAPI parity, CRUD + cascade, seed/pagination/filters, SQLi, CORS :5173/:5174", "5/5 passed"],
            ["01_react_tasks_practice (Vitest + tsc + Vite build)", "StateCounterDemo keys, /tasks useEffect, filtering, network/simulated error state", "3/3 passed; build clean"],
            ["02_ticket_frontend_lab (Vitest + tsc + Vite build)", "Ticket queue + detail + comments, 409 conflict, client + 422 validation, empty/error states", "3/3 passed; build clean"],
            ["Chrome Lighthouse Accessibility Audit (:5174)", "Landmarks, heading order, labels, button names, focus rings, contrast >= 4.5:1", "100/100 (>= 90 pass)"],
        ],
    )
    _add_screenshot_slot(
        doc,
        "SCREENSHOT_7",
        "Figure 7. Chrome Lighthouse Accessibility report for 02_ticket_frontend_lab achieving >= 90 Accessibility score.",
    )
    _add_screenshot_slot(
        doc,
        "SCREENSHOT_8",
        "Figure 8. Automated test and build verification: pytest (CORS backends), Vitest + RTL suites, and tsc + Vite builds.",
    )

    _add_heading(doc, "AI edge-case, accessibility & security review log", level=3)
    _add_table(
        doc,
        ["Check / Risk Area", "Decision & Evidence"],
        [
            ["No direct DOM manipulation", "Accepted: Zero document.getElementById/innerHTML/querySelector calls in components; React state, props, and useRef used throughout."],
            ["Component size & separation", "Accepted: Refactored oversized drafts into <= 145-line modules split cleanly across api/, hooks/, utils/, types/, and components/."],
            ["Environment-configured URLs", "Accepted: Both frontends read import.meta.env.VITE_* with .env.example files committed; zero hardcoded URLs in components."],
            ["Detail reload race condition", "Fixed: Changed TicketDetailPanel loading guard to `loading && !detail` so background reloads after comment/status updates never unmount active controls."],
            ["Client + server validation & 409", "Accepted: Forms validate client-side for UX AND surface FastAPI RFC 9457 422 field errors and 409 Invalid Status Transition alerts."],
        ],
    )

    _add_heading(doc, "7. Day 11 Knowledge check (Row 113)")
    _add_body(
        doc,
        "Q1. Why should a form validate on the client AND the server?\n"
        "Client validation provides instant UX feedback before a network request, while server validation protects data integrity and security because client-side checks can always be bypassed.\n\n"
        "Q2. AI generated a 600-line component. What do you do?\n"
        "Split it into focused single-responsibility components, custom hooks (useTickets/useTasks), typed API clients, and reusable UI primitives enforced by .cursor/rules/frontend-architecture.mdc.\n\n"
        "Q3. Where should API base URLs live?\n"
        "In environment configuration (.env / .env.example via import.meta.env.VITE_API_BASE_URL), never hardcoded inside components.\n\n"
        "Q4. Name one accessibility check for buttons.\n"
        "Verify every button has a clear accessible name (text or aria-label), is keyboard-operable using native <button>, and displays a visible :focus-visible outline.\n\n"
        "My takeaway: Combining repository-level rules files, modular React + TypeScript architecture, RFC 9457 error handling, automated RTL tests, and Lighthouse accessibility audits turns AI-generated UI scaffolding into reliable, accessible production code.",
    )

    return doc


def main() -> None:
    import sys

    target = Path(sys.argv[1]) if len(sys.argv) > 1 else OUTPUT_PATH
    doc = build_document()
    doc.save(target)
    print(f"Generated DOCX: {target}")


if __name__ == "__main__":
    main()
