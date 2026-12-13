# HTTP Methods, Safety & Idempotency Analysis (`/tasks` API — Row 104)

## Definitions
- **Safe**: Calling the method does not alter server resource state (read-only).
- **Idempotent**: Calling the exact same request 1 time vs N times leaves the server resource in the same final state (note: response status codes like `204` vs `404` may differ after deletion, while the server state remains "resource does not exist").

## Endpoint Matrix

| HTTP Method | Endpoint | Purpose | Status Code | Safe? | Idempotent? | Notes |
|---|---|---|---|---|---|---|
| `GET` | `/tasks` | List tasks (optional filters/join) | `200 OK` | Yes | Yes | Read-only collection query. |
| `GET` | `/tasks/{id}` | Fetch single task | `200 OK` / `404` | Yes | Yes | Does not modify DB state. |
| `HEAD` | `/tasks` / `/tasks/{id}` | Fetch headers only (FastAPI auto-supports or explicit) | `200` / `404` | Yes | Yes | Identical to GET without response body. |
| `OPTIONS` | `/tasks` | Discover allowed methods / CORS preflight | `200` / `204` | Yes | Yes | Metadata only. |
| `POST` | `/tasks` | Create a new task | `201 Created` | No | **No** | Calling `POST /tasks` twice creates 2 distinct tasks with different IDs. |
| `PUT` | `/tasks/{id}` | Replace entire task resource | `200 OK` / `404` | No | **Yes** | Sending the full payload N times leaves the exact same task state. |
| `PATCH` | `/tasks/{id}` | Partially update supplied fields | `200 OK` / `404` | No | **Conditional (Yes here)** | Setting absolute fields (`{"completed": true}`) is idempotent; relative increments (`+1`) would not be. |
| `DELETE` | `/tasks/{id}` | Delete a task | `204 No Content` / `404` | No | **Yes (state)** | Resource ends up deleted regardless of repeat calls. |
