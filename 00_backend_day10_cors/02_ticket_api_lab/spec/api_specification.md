# OpenAPI-First Specification — Support Ticket API (`02_ticket_api_lab`)

## 1. Purpose & Design Principles
This specification was authored **before** backend implementation (OpenAPI-first workflow, Day 10 Row 106).
- **Resource-oriented REST**: nouns (`/users`, `/tickets`, `/tickets/{ticket_id}/comments`), standard HTTP methods (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`), and semantic status codes (`200`, `201`, `204`, `404`, `409`, `422`).
- **Persistence**: 3 normalized relational tables (`users`, `tickets`, `comments`) managed via SQLAlchemy 2.0 ORM and versioned Alembic migrations.
- **Safety & Pagination**: Collection endpoints require bounded `page` (`>= 1`) and `page_size` (`1..100`) pagination and support safe ORM filtering by `status`, `priority`, `category`, and keyword search.
- **Consistent Errors**: Every error response uses RFC 9457 / 7807 Problem Details (`application/problem+json`) with `type`, `title`, `status`, `detail`, `instance`, and zero stack traces.

## 2. Database Schema Summary
- **`users`**: `id` (PK), `name`, `email` (unique), `role` (`employee` | `agent` | `admin`), `created_at`
- **`tickets`**: `id` (PK), `title`, `description`, `category`, `status` (`open` | `in_progress` | `resolved` | `closed`), `priority` (`low` | `medium` | `high` | `critical`), `reporter_id` (FK -> `users.id`), `assignee_id` (nullable FK -> `users.id`), `created_at`, `updated_at`
- **`comments`**: `id` (PK), `ticket_id` (FK -> `tickets.id` ON DELETE CASCADE), `author_id` (FK -> `users.id`), `body`, `created_at`

## 3. Allowed Ticket Status Transitions
| Current Status | Allowed Target Statuses |
|---|---|
| `open` | `open`, `in_progress`, `resolved`, `closed` |
| `in_progress` | `in_progress`, `open`, `resolved`, `closed` |
| `resolved` | `resolved`, `in_progress`, `closed` |
| `closed` | `closed`, `open` |

Invalid transitions (e.g., `closed -> resolved`) return `409 Conflict` Problem Details.
