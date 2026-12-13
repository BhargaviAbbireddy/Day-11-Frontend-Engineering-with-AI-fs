"""Integration test fixtures for Support Ticket API using isolated SQLite DB + Alembic."""

from collections.abc import AsyncGenerator, Generator
from pathlib import Path

import httpx
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy.orm import Session, sessionmaker

from app.database import create_db_engine, get_db
from app.main import app


@pytest.fixture()
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture()
def test_db_path(tmp_path: Path) -> Path:
    return tmp_path / "test_tickets.db"


@pytest.fixture()
def test_db_session(
    test_db_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Generator[Session, None, None]:
    db_url = f"sqlite:///{test_db_path}"
    monkeypatch.setenv("TICKETS_DATABASE_URL", db_url)

    project_root = Path(__file__).resolve().parents[1]
    alembic_cfg = Config(str(project_root / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(project_root / "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", db_url)

    # Verify clean migration cycle on an empty DB: upgrade -> downgrade -> upgrade
    command.upgrade(alembic_cfg, "head")
    command.downgrade(alembic_cfg, "base")
    command.upgrade(alembic_cfg, "head")

    engine = create_db_engine(db_url)
    TestingSessionLocal = sessionmaker(
        bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
    )

    with TestingSessionLocal() as session:
        yield session

    engine.dispose()


@pytest.fixture()
async def async_client(test_db_session: Session) -> AsyncGenerator[httpx.AsyncClient, None]:
    def _override_get_db() -> Generator[Session, None, None]:
        yield test_db_session

    app.dependency_overrides[get_db] = _override_get_db
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client
    app.dependency_overrides.clear()
