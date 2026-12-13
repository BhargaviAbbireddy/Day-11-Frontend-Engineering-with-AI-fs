"""Integration tests covering Day 10 Rows 102-105 (/tasks, join, Alembic, Problem Details)."""

from fastapi.testclient import TestClient


def test_health_and_empty_tasks(client: TestClient) -> None:
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "database": "connected"}

    listing = client.get("/tasks")
    assert listing.status_code == 200
    assert listing.json() == []


def test_crud_with_related_category_join_and_due_date(client: TestClient) -> None:
    # Create category (201)
    cat_res = client.post(
        "/categories",
        json={"name": "Backend", "description": "FastAPI and database tasks"},
    )
    assert cat_res.status_code == 201
    category_id = cat_res.json()["id"]

    # Create task linked to category with due_date (migrated column)
    create_res = client.post(
        "/tasks",
        json={
            "title": "Implement Alembic migrations",
            "description": "Add due_date column cleanly",
            "priority": "high",
            "due_date": "2026-12-20",
            "category_id": category_id,
        },
    )
    assert create_res.status_code == 201
    task = create_res.json()
    task_id = task["id"]
    assert task["due_date"] == "2026-12-20"
    assert task["category"]["name"] == "Backend"

    # Join query by category_name
    joined = client.get("/tasks", params={"category_name": "Backend"})
    assert joined.status_code == 200
    assert len(joined.json()) == 1
    assert joined.json()[0]["id"] == task_id

    # PUT full replacement (idempotent)
    put_payload = {
        "title": "Implement Alembic migrations v2",
        "description": "Updated via PUT",
        "completed": False,
        "priority": "medium",
        "due_date": "2026-12-22",
        "category_id": category_id,
    }
    put_res1 = client.put(f"/tasks/{task_id}", json=put_payload)
    put_res2 = client.put(f"/tasks/{task_id}", json=put_payload)
    assert put_res1.status_code == 200
    assert put_res2.status_code == 200
    assert put_res1.json()["title"] == put_res2.json()["title"] == "Implement Alembic migrations v2"

    # PATCH partial update
    patch_res = client.patch(f"/tasks/{task_id}", json={"completed": True})
    assert patch_res.status_code == 200
    assert patch_res.json()["completed"] is True
    assert patch_res.json()["title"] == "Implement Alembic migrations v2"

    # DELETE returns 204 No Content
    del_res = client.delete(f"/tasks/{task_id}")
    assert del_res.status_code == 204
    assert del_res.content == b""

    # Subsequent GET returns 404 Problem Details
    after_del = client.get(f"/tasks/{task_id}")
    assert after_del.status_code == 404


def test_problem_details_for_404_409_and_422(client: TestClient) -> None:
    # 1. Missing task -> 404 RFC 9457 Problem Details
    missing = client.get("/tasks/9999")
    assert missing.status_code == 404
    assert missing.headers["content-type"].startswith("application/problem+json")
    body = missing.json()
    assert set(["type", "title", "status", "detail", "instance"]).issubset(body.keys())
    assert body["status"] == 404
    assert body["title"] == "Task Not Found"

    # 2. Invalid payload -> 422 Problem Details
    invalid = client.post("/tasks", json={"title": "", "priority": "urgent"})
    assert invalid.status_code == 422
    assert invalid.headers["content-type"].startswith("application/problem+json")
    err_body = invalid.json()
    assert err_body["status"] == 422
    assert err_body["title"] == "Validation Error"
    assert isinstance(err_body.get("errors"), list)
    assert len(err_body["errors"]) >= 1

    # 3. Duplicate category -> 409 Problem Details
    assert client.post("/categories", json={"name": "Infra"}).status_code == 201
    dup = client.post("/categories", json={"name": "Infra"})
    assert dup.status_code == 409
    assert dup.headers["content-type"].startswith("application/problem+json")
    assert dup.json()["title"] == "Duplicate Category"


def test_cors_allows_vite_dev_origins(client: TestClient) -> None:
    preflight = client.options(
        "/tasks",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers.get("access-control-allow-origin") == "http://localhost:5173"

    resp = client.get("/tasks", headers={"Origin": "http://localhost:5173"})
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == "http://localhost:5173"

