# Support Ticket API — Day 10 Practical Lab (`FS02`)

OpenAPI-first persistent Ticket API built with **FastAPI**, **SQLAlchemy 2.0**, **Alembic**, **SQLite**, and **pytest + httpx**.

## Project Structure
```text
02_ticket_api_lab/
├── spec/
│   ├── api_specification.md      # OpenAPI-first design contract & status rules
│   └── openapi_spec.yaml         # Design-first OpenAPI 3.1 specification
├── alembic/
│   ├── env.py
│   └── versions/
│       └── 001_initial_ticket_schema.py
├── app/
│   ├── database.py               # Engine, SQLite FK pragma, get_db dependency
│   ├── exceptions.py             # RFC 9457 Problem Details JSON handlers
│   ├── main.py                   # FastAPI entrypoint + /health
│   ├── models.py                 # User, Ticket, Comment ORM models
│   ├── pagination.py             # Reusable pagination helper
│   ├── queries.py                # Shared 404 lookup queries
│   ├── schemas.py                # Pydantic v2 validation schemas
│   ├── seed.py                   # Synthetic-only idempotent seed script
│   └── routers/
│       ├── comments.py
│       ├── tickets.py
│       └── users.py
├── tests/
│   ├── conftest.py               # Isolated test SQLite DB + Alembic upgrade
│   └── test_tickets_integration.py
├── alembic.ini
├── openapi.json                  # Exported live OpenAPI schema
└── pyproject.toml
```

## Setup & Run (Step by Step)
1. **Install dependencies with `uv`**:
   ```powershell
   uv sync
   ```
2. **Apply database migrations on a clean SQLite database**:
   ```powershell
   uv run alembic upgrade head
   ```
3. **Seed synthetic sample data (4 users, 12 tickets, comments)**:
   ```powershell
   uv run python -m app.seed
   ```
4. **Start the API server**:
   ```powershell
   uv run uvicorn app.main:app --reload --port 8000
   ```
5. **Inspect Swagger UI & OpenAPI JSON**:
   - Swagger UI: http://127.0.0.1:8000/docs
   - ReDoc: http://127.0.0.1:8000/redoc
   - OpenAPI JSON: http://127.0.0.1:8000/openapi.json

## Run Integration Tests
```powershell
uv run pytest -v
```

## Example Requests
```powershell
# Health check
curl http://127.0.0.1:8000/health

# Paginated + filtered tickets (status=open, priority=high, page 1)
curl "http://127.0.0.1:8000/tickets?status=open&priority=high&page=1&page_size=5"

# Trigger 404 Problem Details
curl -i http://127.0.0.1:8000/tickets/99999
```
