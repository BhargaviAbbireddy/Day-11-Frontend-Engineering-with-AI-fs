"""End-to-end integration tests for Support Ticket API Lab (Row 106)."""

import json
from pathlib import Path

import httpx
import pytest
from sqlalchemy.orm import Session

from app.main import app
from app.seed import seed_database


@pytest.mark.anyio
async def test_health_and_openapi_matches_design_spec(async_client: httpx.AsyncClient) -> None:
    health = await async_client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "database": "connected"}

    spec_path = Path(__file__).resolve().parents[1] / "spec" / "openapi_spec.json"
    designed = json.loads(spec_path.read_text(encoding="utf-8"))
    live_openapi = app.openapi()

    for path, methods in designed["paths"].items():
        assert path in live_openapi["paths"], f"Designed path missing from FastAPI app: {path}"
        for method in methods:
            assert method in live_openapi["paths"][path], (
                f"Designed method {method.upper()} missing on {path}"
            )


@pytest.mark.anyio
async def test_user_ticket_comment_crud_and_cascade(async_client: httpx.AsyncClient) -> None:
    # Create reporter and agent users
    reporter_res = await async_client.post(
        "/users",
        json={"name": "Reporter One", "email": "reporter1@example.com", "role": "employee"},
    )
    assert reporter_res.status_code == 201
    reporter_id = reporter_res.json()["id"]

    agent_res = await async_client.post(
        "/users",
        json={"name": "Agent One", "email": "agent1@example.com", "role": "agent"},
    )
    assert agent_res.status_code == 201
    agent_id = agent_res.json()["id"]

    # Duplicate email yields 409 Problem Details
    dup_res = await async_client.post(
        "/users",
        json={"name": "Duplicate", "email": "reporter1@example.com", "role": "employee"},
    )
    assert dup_res.status_code == 409
    assert dup_res.headers["content-type"].startswith("application/problem+json")

    # Create ticket -> 201
    ticket_res = await async_client.post(
        "/tickets",
        json={
            "title": "Laptop cannot connect to printer",
            "description": "Office printer on floor 2 shows offline in system settings.",
            "category": "hardware",
            "priority": "high",
            "reporter_id": reporter_id,
            "assignee_id": agent_id,
        },
    )
    assert ticket_res.status_code == 201
    ticket = ticket_res.json()
    ticket_id = ticket["id"]
    assert ticket["status"] == "open"
    assert ticket["reporter"]["email"] == "reporter1@example.com"
    assert ticket["assignee"]["email"] == "agent1@example.com"

    # Add comment -> 201
    comment_res = await async_client.post(
        f"/tickets/{ticket_id}/comments",
        json={"author_id": agent_id, "body": "Checking spooler service on floor 2."},
    )
    assert comment_res.status_code == 201
    assert comment_res.json()["author"]["name"] == "Agent One"

    # Fetch ticket detail includes comments
    detail = await async_client.get(f"/tickets/{ticket_id}")
    assert detail.status_code == 200
    assert len(detail.json()["comments"]) == 1

    # PATCH status open -> in_progress -> resolved -> closed
    p1 = await async_client.patch(f"/tickets/{ticket_id}", json={"status": "in_progress"})
    assert p1.status_code == 200
    assert p1.json()["status"] == "in_progress"

    p2 = await async_client.patch(f"/tickets/{ticket_id}", json={"status": "closed"})
    assert p2.status_code == 200
    assert p2.json()["status"] == "closed"

    # Invalid transition closed -> resolved returns 409 Problem Details
    bad_transition = await async_client.patch(f"/tickets/{ticket_id}", json={"status": "resolved"})
    assert bad_transition.status_code == 409
    assert bad_transition.headers["content-type"].startswith("application/problem+json")
    assert bad_transition.json()["title"] == "Invalid Status Transition"

    # DELETE ticket -> 204 and cascades comments
    del_res = await async_client.delete(f"/tickets/{ticket_id}")
    assert del_res.status_code == 204
    assert (await async_client.get(f"/tickets/{ticket_id}")).status_code == 404
    assert (await async_client.get(f"/tickets/{ticket_id}/comments")).status_code == 404


@pytest.mark.anyio
async def test_seed_pagination_and_filtering(
    async_client: httpx.AsyncClient,
    test_db_session: Session,
) -> None:
    first_seed = seed_database(test_db_session)
    assert first_seed == {"users_created": 4, "tickets_created": 12, "comments_created": 6}

    # Verify idempotency of seed script
    second_seed = seed_database(test_db_session)
    assert second_seed == {"users_created": 0, "tickets_created": 0, "comments_created": 0}

    # Pagination page 1 & page 2 (page_size=5 over 12 tickets -> 3 pages)
    page1 = await async_client.get("/tickets", params={"page": 1, "page_size": 5})
    assert page1.status_code == 200
    data1 = page1.json()
    assert data1["total"] == 12
    assert data1["total_pages"] == 3
    assert len(data1["items"]) == 5
    assert data1["has_next"] is True
    assert data1["has_prev"] is False

    page3 = await async_client.get("/tickets", params={"page": 3, "page_size": 5})
    assert page3.status_code == 200
    data3 = page3.json()
    assert len(data3["items"]) == 2
    assert data3["has_next"] is False
    assert data3["has_prev"] is True

    # Filter by status=open and priority=high
    filtered = await async_client.get(
        "/tickets", params={"status": "open", "priority": "high"}
    )
    assert filtered.status_code == 200
    items = filtered.json()["items"]
    assert len(items) == 1
    assert all(item["status"] == "open" and item["priority"] == "high" for item in items)


@pytest.mark.anyio
async def test_validation_errors_and_sql_injection_safety(
    async_client: httpx.AsyncClient,
    test_db_session: Session,
) -> None:
    seed_database(test_db_session)

    # Validation error -> 422 Problem Details
    bad_payload = await async_client.post(
        "/tickets",
        json={
            "title": "ab",
            "description": "x",
            "category": "",
            "priority": "super_urgent",
            "reporter_id": 1,
        },
    )
    assert bad_payload.status_code == 422
    assert bad_payload.headers["content-type"].startswith("application/problem+json")
    assert "errors" in bad_payload.json()

    # Missing resource -> 404 Problem Details without stack trace
    missing = await async_client.get("/tickets/999999")
    assert missing.status_code == 404
    assert missing.headers["content-type"].startswith("application/problem+json")
    assert set(["type", "title", "status", "detail", "instance"]).issubset(missing.json().keys())

    # SQL injection attempt in search query must be safely parameterised (returns 0 rows, no crash)
    sqli_attempt = await async_client.get(
        "/tickets",
        params={"search": "' OR 1=1; DROP TABLE tickets; --"},
    )
    assert sqli_attempt.status_code == 200
    assert sqli_attempt.json()["total"] == 0

    # Confirm tickets table is completely intact after SQLi test
    still_intact = await async_client.get("/tickets")
    assert still_intact.status_code == 200
    assert still_intact.json()["total"] == 12


@pytest.mark.anyio
async def test_cors_allows_frontend_origins(async_client: httpx.AsyncClient) -> None:
    for origin in ("http://localhost:5173", "http://localhost:5174"):
        preflight = await async_client.options(
            "/tickets",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "PATCH",
            },
        )
        assert preflight.status_code == 200
        assert preflight.headers.get("access-control-allow-origin") == origin

