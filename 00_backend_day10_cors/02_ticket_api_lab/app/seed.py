"""Idempotent synthetic seed script for the Support Ticket API Lab.

Usage:
    uv run python -m app.seed
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Comment, Ticket, TicketPriority, TicketStatus, User, UserRole

SYNTHETIC_USERS = [
    {"name": "Alice Sample", "email": "alice.employee@example.com", "role": UserRole.EMPLOYEE.value},
    {"name": "Bob Sample", "email": "bob.employee@example.com", "role": UserRole.EMPLOYEE.value},
    {"name": "Carol Support", "email": "carol.agent@example.com", "role": UserRole.AGENT.value},
    {"name": "Dave Operations", "email": "dave.admin@example.com", "role": UserRole.ADMIN.value},
]

SYNTHETIC_TICKETS = [
    {
        "title": "Synthetic: Laptop VPN client disconnects every 15 minutes",
        "description": "Test case ticket: corporate VPN drops during video calls on office Wi-Fi.",
        "category": "network",
        "status": TicketStatus.OPEN.value,
        "priority": TicketPriority.HIGH.value,
        "reporter_email": "alice.employee@example.com",
        "assignee_email": "carol.agent@example.com",
        "comments": [
            ("carol.agent@example.com", "Investigating VPN timeout logs in test environment."),
        ],
    },
    {
        "title": "Synthetic: Request IDE license activation for Python track",
        "description": "Test case ticket: developer workstation requires approved editor plugin activation.",
        "category": "software",
        "status": TicketStatus.IN_PROGRESS.value,
        "priority": TicketPriority.MEDIUM.value,
        "reporter_email": "bob.employee@example.com",
        "assignee_email": "carol.agent@example.com",
        "comments": [
            ("bob.employee@example.com", "Added workstation asset tag ST-0042."),
            ("carol.agent@example.com", "License queued for automated provisioning."),
        ],
    },
    {
        "title": "Synthetic: Production staging DB connection pool exhausted",
        "description": "Test case ticket: staging API returns 503 under synthetic load test.",
        "category": "infrastructure",
        "status": TicketStatus.OPEN.value,
        "priority": TicketPriority.CRITICAL.value,
        "reporter_email": "bob.employee@example.com",
        "assignee_email": "dave.admin@example.com",
        "comments": [
            ("dave.admin@example.com", "Checking SQLAlchemy pool_size and timeout settings."),
        ],
    },
    {
        "title": "Synthetic: Conference room HDMI adapter replacement",
        "description": "Test case ticket: Room 3B HDMI dongle flickers during demos.",
        "category": "hardware",
        "status": TicketStatus.RESOLVED.value,
        "priority": TicketPriority.LOW.value,
        "reporter_email": "alice.employee@example.com",
        "assignee_email": "carol.agent@example.com",
        "comments": [
            ("carol.agent@example.com", "Replaced cable and verified display output."),
        ],
    },
    {
        "title": "Synthetic: Passwordless SSO login loop on staging portal",
        "description": "Test case ticket: test user redirected back to login page after callback.",
        "category": "access",
        "status": TicketStatus.IN_PROGRESS.value,
        "priority": TicketPriority.HIGH.value,
        "reporter_email": "alice.employee@example.com",
        "assignee_email": "dave.admin@example.com",
        "comments": [],
    },
    {
        "title": "Synthetic: Add read-only access to analytics sandbox",
        "description": "Test case ticket: grant synthetic QA account read access to sandbox schema.",
        "category": "access",
        "status": TicketStatus.CLOSED.value,
        "priority": TicketPriority.LOW.value,
        "reporter_email": "bob.employee@example.com",
        "assignee_email": "dave.admin@example.com",
        "comments": [
            ("dave.admin@example.com", "Access granted and verified; closing synthetic request."),
        ],
    },
    {
        "title": "Synthetic: CI pipeline Docker build cache miss",
        "description": "Test case ticket: GitHub Actions build takes 8m instead of 2m due to cache key.",
        "category": "devops",
        "status": TicketStatus.OPEN.value,
        "priority": TicketPriority.MEDIUM.value,
        "reporter_email": "alice.employee@example.com",
        "assignee_email": None,
        "comments": [],
    },
    {
        "title": "Synthetic: Keyboard USB-C port intermittent on desk 14",
        "description": "Test case ticket: docking station USB hub resets intermittently.",
        "category": "hardware",
        "status": TicketStatus.OPEN.value,
        "priority": TicketPriority.LOW.value,
        "reporter_email": "bob.employee@example.com",
        "assignee_email": None,
        "comments": [],
    },
    {
        "title": "Synthetic: Reset MFA token for synthetic QA account",
        "description": "Test case ticket: QA device replaced; requires new MFA enrollment.",
        "category": "access",
        "status": TicketStatus.RESOLVED.value,
        "priority": TicketPriority.HIGH.value,
        "reporter_email": "alice.employee@example.com",
        "assignee_email": "carol.agent@example.com",
        "comments": [],
    },
    {
        "title": "Synthetic: Slow query on ticket archive export",
        "description": "Test case ticket: exporting 50k synthetic tickets exceeds 5 seconds.",
        "category": "infrastructure",
        "status": TicketStatus.IN_PROGRESS.value,
        "priority": TicketPriority.CRITICAL.value,
        "reporter_email": "bob.employee@example.com",
        "assignee_email": "dave.admin@example.com",
        "comments": [],
    },
    {
        "title": "Synthetic: Update SSL test cert on local gateway",
        "description": "Test case ticket: self-signed dev certificate expires next week.",
        "category": "network",
        "status": TicketStatus.CLOSED.value,
        "priority": TicketPriority.MEDIUM.value,
        "reporter_email": "alice.employee@example.com",
        "assignee_email": "dave.admin@example.com",
        "comments": [],
    },
    {
        "title": "Synthetic: Request extra monitor arm for ergonomic setup",
        "description": "Test case ticket: synthetic workstation setup request.",
        "category": "hardware",
        "status": TicketStatus.OPEN.value,
        "priority": TicketPriority.MEDIUM.value,
        "reporter_email": "bob.employee@example.com",
        "assignee_email": "carol.agent@example.com",
        "comments": [],
    },
]


def seed_database(db: Session) -> dict[str, int]:
    """Insert synthetic users, tickets, and comments idempotently."""
    users_by_email: dict[str, User] = {}
    users_created = 0

    for item in SYNTHETIC_USERS:
        existing = db.scalar(select(User).where(User.email == item["email"]))
        if existing is None:
            user = User(**item)
            db.add(user)
            db.flush()
            users_by_email[user.email] = user
            users_created += 1
        else:
            users_by_email[existing.email] = existing

    tickets_created = 0
    comments_created = 0

    for spec in SYNTHETIC_TICKETS:
        existing_ticket = db.scalar(select(Ticket).where(Ticket.title == spec["title"]))
        if existing_ticket is not None:
            continue

        reporter = users_by_email[spec["reporter_email"]]
        assignee = users_by_email[spec["assignee_email"]] if spec["assignee_email"] else None
        ticket = Ticket(
            title=spec["title"],
            description=spec["description"],
            category=spec["category"],
            status=spec["status"],
            priority=spec["priority"],
            reporter_id=reporter.id,
            assignee_id=assignee.id if assignee else None,
        )
        db.add(ticket)
        db.flush()
        tickets_created += 1

        for author_email, body in spec["comments"]:
            comment = Comment(
                ticket_id=ticket.id,
                author_id=users_by_email[author_email].id,
                body=body,
            )
            db.add(comment)
            comments_created += 1

    db.commit()
    return {
        "users_created": users_created,
        "tickets_created": tickets_created,
        "comments_created": comments_created,
    }


def main() -> None:
    with SessionLocal() as db:
        summary = seed_database(db)
    print(
        f"Seed complete (synthetic data only): "
        f"{summary['users_created']} users, "
        f"{summary['tickets_created']} tickets, "
        f"{summary['comments_created']} comments created."
    )


if __name__ == "__main__":
    main()
