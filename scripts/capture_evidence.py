"""Start Day 11 backends + React frontends, capture Playwright UI screenshots,
run Chrome Lighthouse Accessibility audit (>= 90), and capture test/build output.

Usage:
    uv run --offline --with pillow python scripts/capture_evidence.py
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS_DIR = ROOT / "screenshots"
TASKS_BACKEND = ROOT / "00_backend_day10_cors" / "01_tasks_api_practice"
TICKET_BACKEND = ROOT / "00_backend_day10_cors" / "02_ticket_api_lab"
PRACTICE_FRONTEND = ROOT / "01_react_tasks_practice"
TICKET_FRONTEND = ROOT / "02_ticket_frontend_lab"
LIGHTHOUSE_DIR = ROOT / "03_quiz_and_review" / "lighthouse"


def wait_for_http(url: str, timeout: float = 25.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.5) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(0.35)
    raise TimeoutError(f"Service did not become ready at {url}")


def stitch_vertical(top_path: Path, bottom_path: Path, out_path: Path, labels: tuple[str, str]) -> None:
    img1 = Image.open(top_path).convert("RGB")
    img2 = Image.open(bottom_path).convert("RGB")
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 16)
    banner_h = 30
    gap = 12
    width = max(img1.width, img2.width)
    total_h = banner_h * 2 + img1.height + img2.height + gap
    canvas = Image.new("RGB", (width, total_h), color=(241, 245, 249))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([(0, 0), (width, banner_h)], fill=(29, 66, 106))
    draw.text((14, 7), labels[0], font=font, fill=(255, 255, 255))
    canvas.paste(img1, (0, banner_h))

    y2 = banner_h + img1.height + gap
    draw.rectangle([(0, y2), (width, y2 + banner_h)], fill=(29, 66, 106))
    draw.text((14, y2 + 7), labels[1], font=font, fill=(255, 255, 255))
    canvas.paste(img2, (0, y2 + banner_h))

    canvas.save(out_path, format="PNG")


def render_terminal_png(title: str, lines: list[str], output_path: Path) -> None:
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 14)
    title_font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 13)
    padding_x, padding_y, header_h, line_h, max_width = 16, 12, 28, 19, 980

    wrapped: list[str] = []
    for raw in lines:
        line = ANSI_ESCAPE_RE.sub("", raw).rstrip("\r\n")
        if len(line) <= 110:
            wrapped.append(line)
        else:
            while len(line) > 110:
                wrapped.append(line[:110])
                line = "  " + line[110:]
            if line:
                wrapped.append(line)

    img_h = header_h + padding_y * 2 + max(len(wrapped), 1) * line_h + 20
    img = Image.new("RGB", (max_width, img_h), color=(18, 24, 38))
    draw = ImageDraw.Draw(img)
    draw.rectangle([(0, 0), (max_width, header_h)], fill=(30, 41, 59))
    draw.line([(0, header_h), (max_width, header_h)], fill=(51, 65, 85), width=1)
    draw.text((padding_x, 7), title, font=title_font, fill=(203, 213, 225))

    y = header_h + padding_y
    for line in wrapped:
        color = (226, 232, 240)
        if line.startswith("$ "):
            color = (125, 211, 252)
        elif "PASSED" in line or "passed" in line or "built in" in line:
            color = (134, 239, 172)
        elif "FAIL" in line or "Error" in line:
            color = (253, 186, 116)
        draw.text((padding_x, y), line, font=font, fill=color)
        y += line_h

    draw.rectangle([(padding_x, y + 4), (padding_x + 9, y + 20)], fill=(226, 232, 240))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG")
    print(f"Saved {output_path.relative_to(ROOT)}")


def run_cmd(cmd: list[str], cwd: Path) -> str:
    env = {**os.environ, "NO_COLOR": "1", "FORCE_COLOR": "0"}
    res = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, check=True)
    return ANSI_ESCAPE_RE.sub("", ((res.stdout or "") + (res.stderr or "")).strip())


def run_lighthouse(url: str) -> float | None:
    LIGHTHOUSE_DIR.mkdir(parents=True, exist_ok=True)
    base_out = LIGHTHOUSE_DIR / "lighthouse_report"
    cmd = [
        "npx.cmd",
        "--yes",
        "lighthouse",
        url,
        "--only-categories=accessibility",
        "--output=json",
        "--output=html",
        f"--output-path={base_out}",
        "--chrome-flags=--headless=new --no-sandbox",
    ]
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    json_path = Path(f"{base_out}.report.json")
    if res.returncode != 0 or not json_path.exists():
        print("Lighthouse failed:", res.stderr[-400:])
        return None
    data = json.loads(json_path.read_text(encoding="utf-8"))
    score = data["categories"]["accessibility"]["score"] * 100
    print(f"Lighthouse Accessibility Score: {score:.0f}/100")
    return score


def ensure_backend_venv(backend_dir: Path) -> str:
    py_exe = backend_dir / ".venv" / "Scripts" / "python.exe"
    if not py_exe.exists():
        subprocess.run(["uv", "sync"], cwd=backend_dir, check=True)
    return str(py_exe)


def ensure_frontend_deps(frontend_dir: Path) -> None:
    if not (frontend_dir / "node_modules").exists():
        subprocess.run(["npm.cmd", "install"], cwd=frontend_dir, check=True)


def main() -> None:
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    tasks_py = ensure_backend_venv(TASKS_BACKEND)
    ticket_py = ensure_backend_venv(TICKET_BACKEND)
    ensure_frontend_deps(PRACTICE_FRONTEND)
    ensure_frontend_deps(TICKET_FRONTEND)

    # 1. Run test & build suite for screenshot 8
    tasks_backend_test = run_cmd([tasks_py, "-m", "pytest", "-q"], TASKS_BACKEND)
    ticket_backend_test = run_cmd([ticket_py, "-m", "pytest", "-q"], TICKET_BACKEND)
    practice_test = run_cmd(["npm.cmd", "test"], PRACTICE_FRONTEND)
    practice_build = run_cmd(["npm.cmd", "run", "build"], PRACTICE_FRONTEND)
    ticket_test = run_cmd(["npm.cmd", "test"], TICKET_FRONTEND)
    ticket_build = run_cmd(["npm.cmd", "run", "build"], TICKET_FRONTEND)

    term_lines = [
        "$ cd 00_backend_day10_cors/01_tasks_api_practice && uv run pytest -q",
        *[ln for ln in tasks_backend_test.splitlines() if "passed" in ln or ln.startswith("....")][-2:],
        "$ cd 00_backend_day10_cors/02_ticket_api_lab && uv run pytest -q",
        *[ln for ln in ticket_backend_test.splitlines() if "passed" in ln or ln.startswith("....")][-2:],
        "$ cd 01_react_tasks_practice && npm test && npm run build",
        *[ln for ln in practice_test.splitlines() if ln.strip()][-5:],
        *[ln for ln in practice_build.splitlines() if "built in" in ln or "dist/" in ln][-3:],
        "$ cd 02_ticket_frontend_lab && npm test && npm run build",
        *[ln for ln in ticket_test.splitlines() if ln.strip()][-5:],
        *[ln for ln in ticket_build.splitlines() if "built in" in ln or "dist/" in ln][-3:],
    ]
    render_terminal_png(
        "Day 11 | pytest (CORS backends) + vitest + tsc + vite build",
        term_lines,
        SCREENSHOTS_DIR / "screenshot_8_tests_and_build.png",
    )

    # 2. Boot live backends + Vite preview servers
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp_path = Path(tmp)
        tasks_env = os.environ.copy()
        tasks_env["TASKS_DATABASE_URL"] = f"sqlite:///{tmp_path / 'tasks.db'}"
        ticket_env = os.environ.copy()
        ticket_env["TICKETS_DATABASE_URL"] = f"sqlite:///{tmp_path / 'tickets.db'}"

        subprocess.run([tasks_py, "-m", "alembic", "upgrade", "head"], cwd=TASKS_BACKEND, env=tasks_env, check=True)
        subprocess.run([tasks_py, "-m", "app.seed"], cwd=TASKS_BACKEND, env=tasks_env, check=True)
        subprocess.run([ticket_py, "-m", "alembic", "upgrade", "head"], cwd=TICKET_BACKEND, env=ticket_env, check=True)
        subprocess.run([ticket_py, "-m", "app.seed"], cwd=TICKET_BACKEND, env=ticket_env, check=True)

        procs = [
            subprocess.Popen([tasks_py, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8001"], cwd=TASKS_BACKEND, env=tasks_env),
            subprocess.Popen([ticket_py, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"], cwd=TICKET_BACKEND, env=ticket_env),
            subprocess.Popen(["npm.cmd", "run", "preview", "--", "--host", "127.0.0.1", "--port", "5173"], cwd=PRACTICE_FRONTEND),
            subprocess.Popen(["npm.cmd", "run", "preview", "--", "--host", "127.0.0.1", "--port", "5174"], cwd=TICKET_FRONTEND),
        ]

        try:
            wait_for_http("http://127.0.0.1:8001/health")
            wait_for_http("http://127.0.0.1:8000/health")
            wait_for_http("http://127.0.0.1:5173")
            wait_for_http("http://127.0.0.1:5174")

            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                ctx = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=2)
                page = ctx.new_page()

                # Screenshot 1: Row 109 React Fundamentals
                page.goto("http://127.0.0.1:5173", wait_until="networkidle")
                page.wait_for_selector("text=Enable CORSMiddleware for http://localhost:5173")
                page.get_by_role("button", name="Increase (+1)").click()
                page.get_by_role("button", name="Increase (+1)").click()
                page.fill("#practice-item-input", "Verify stable React list keys")
                page.get_by_role("button", name="Add Item").click()
                page.locator("section[aria-labelledby='fundamentals-heading']").screenshot(
                    path=str(SCREENSHOTS_DIR / "screenshot_1_react_fundamentals.png")
                )
                print("Captured screenshot_1_react_fundamentals.png")

                # Screenshot 2: Rows 110-111 /tasks connected + POST task + TaskCard & TaskFilterBar
                page.fill("#task-title", "Verify Playwright & Lighthouse Accessibility")
                page.select_option("#task-priority", "high")
                page.get_by_role("button", name="POST Task to API").click()
                page.wait_for_selector("text=Verify Playwright & Lighthouse Accessibility")
                page.locator("section[aria-labelledby='api-tasks-heading']").screenshot(
                    path=str(SCREENSHOTS_DIR / "screenshot_2_tasks_api_connected.png")
                )
                print("Captured screenshot_2_tasks_api_connected.png")

                # Screenshot 3: Empty State + Simulated API Down Error State
                empty_tmp = tmp_path / "empty_state.png"
                error_tmp = tmp_path / "error_state.png"
                page.fill("#tasks-search", "no-matching-task-xyz")
                page.wait_for_selector("text=No tasks match the current view")
                page.locator(".state-empty").screenshot(path=str(empty_tmp))

                page.get_by_role("button", name="Clear Filters").click()
                page.get_by_role("button", name="Simulate API Down").click()
                page.wait_for_selector("text=Unable to load /tasks from API")
                page.locator(".state-error").screenshot(path=str(error_tmp))
                stitch_vertical(
                    empty_tmp,
                    error_tmp,
                    SCREENSHOTS_DIR / "screenshot_3_tasks_loading_empty_error.png",
                    ("Empty State (0 matching tasks)", "Error State (API Down / Retry Banner)"),
                )
                print("Captured screenshot_3_tasks_loading_empty_error.png")

                # Screenshot 4: Row 112 Ticket List + Filters + Pagination
                page.goto("http://127.0.0.1:5174", wait_until="networkidle")
                page.wait_for_selector("text=Support Ticket Desk")
                page.wait_for_selector("text=Synthetic: Request extra monitor arm for ergonomic setup")
                page.screenshot(path=str(SCREENSHOTS_DIR / "screenshot_4_ticket_list_filters.png"))
                print("Captured screenshot_4_ticket_list_filters.png")

                # Screenshot 6: Navigate to page 2, select Ticket #1, post comment, change status
                page.get_by_role("button", name="Next").click()
                page.wait_for_selector("text=Synthetic: Laptop VPN client disconnects every 15 minutes")
                page.get_by_role(
                    "button", name="Synthetic: Laptop VPN client disconnects every 15 minutes"
                ).click()
                page.wait_for_selector("text=Investigating VPN timeout logs in test environment.")
                page.fill("#comment-body", "Verified client CORS & status workflow in Day 11 UI.")
                page.get_by_role("button", name="Post Comment").click()
                page.wait_for_selector("text=Verified client CORS & status workflow in Day 11 UI.")
                page.select_option("#detail-status-select", "in_progress")
                page.get_by_role("button", name="Save Status & Assignee").click()
                page.wait_for_selector("aside .badge-status-in_progress")
                page.locator("aside[aria-labelledby='detail-heading']").screenshot(
                    path=str(SCREENSHOTS_DIR / "screenshot_6_ticket_detail_comments.png")
                )
                print("Captured screenshot_6_ticket_detail_comments.png")

                # Screenshot 5: Create Ticket client validation + FastAPI 422 Problem Details
                client_err_tmp = tmp_path / "create_client_422.png"
                server_err_tmp = tmp_path / "create_server_422.png"
                page.get_by_role("button", name="+ New Ticket").click()
                page.get_by_role("button", name="Submit Ticket").click()
                page.wait_for_selector("text=Title must be at least 3 characters.")
                page.locator("section[aria-labelledby='create-ticket-heading']").screenshot(
                    path=str(client_err_tmp)
                )

                page.fill("#create-title", "ab")
                page.fill("#create-description", "bad")
                page.check("#bypass-client-validation")
                page.get_by_role("button", name="Submit Ticket").click()
                page.wait_for_selector("text=Validation Error (HTTP 422)")
                page.locator("section[aria-labelledby='create-ticket-heading']").screenshot(
                    path=str(server_err_tmp)
                )
                stitch_vertical(
                    client_err_tmp,
                    server_err_tmp,
                    SCREENSHOTS_DIR / "screenshot_5_ticket_create_validation.png",
                    ("Client-Side Validation (Inline UX Feedback)", "Server-Side Validation (FastAPI 422 Problem Details)"),
                )
                print("Captured screenshot_5_ticket_create_validation.png")

                # Screenshot 7: Lighthouse Accessibility Audit
                score = run_lighthouse("http://127.0.0.1:5174")
                html_report = LIGHTHOUSE_DIR / "lighthouse_report.report.html"
                if score is not None and html_report.exists():
                    page.goto(html_report.as_uri(), wait_until="networkidle")
                    time.sleep(0.7)
                    page.screenshot(path=str(SCREENSHOTS_DIR / "screenshot_7_lighthouse_accessibility.png"))
                    print("Captured screenshot_7_lighthouse_accessibility.png")

                browser.close()
        finally:
            for p in procs:
                p.terminate()
            for p in procs:
                try:
                    p.wait(timeout=5)
                except Exception:
                    p.kill()


if __name__ == "__main__":
    main()
