"""Shared fixtures. The tests run against a real PostgreSQL in a throwaway container."""

import os

# Set before the app is imported. Environment variables win over server/.env, so
# the tests can never reach a developer's own database.
os.environ["DB_URL"] = "postgresql+asyncpg://unused:unused@127.0.0.1:1/unused"
os.environ["JWT_SECRET"] = "test-secret-that-is-at-least-32-characters"

# pylint: disable=wrong-import-position
import asyncio
from collections.abc import AsyncGenerator, Awaitable, Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeVar

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool
from testcontainers.community.postgres import PostgresContainer

from main import app
from src.config import settings
from src.database import Base, get_db
from src.models.citiesModel import City
from src.models.neighborhoodsModel import Neighborhood
from src.models.usersModel import User
from src.services.jwtService import JWTService

SERVER_DIR = Path(__file__).resolve().parent.parent

T = TypeVar("T")
RunInDb = Callable[[Callable[[AsyncSession], Awaitable[T]]], T]


@dataclass(frozen=True)
class Account:
    """A user in the database and the headers that log them in."""

    id: int
    headers: dict[str, str]


def listing(neighborhood_id: int, /, **changes: Any) -> dict[str, Any]:
    """A valid request body for a listing, with any changes a test needs."""
    return {
        "description": "Two rooms near the park",
        "price": 120_000,
        "area": 65,
        "neighborhood_id": neighborhood_id,
        **changes,
    }


@pytest.fixture(scope="session")
def alembic_config() -> Config:
    config = Config(SERVER_DIR / "alembic.ini")
    config.set_main_option("script_location", str(SERVER_DIR / "migrations"))
    return config


@pytest.fixture(scope="session")
def db_url(alembic_config: Config) -> Iterator[str]:
    """Starts PostgreSQL and builds the schema with the real migrations."""
    with PostgresContainer("postgres:17-alpine", driver="asyncpg") as postgres:
        settings.db_url = postgres.get_connection_url()
        command.upgrade(alembic_config, "head")
        yield settings.db_url


@pytest.fixture
def run_in_db(db_url: str) -> Iterator[RunInDb]:  # type: ignore[type-arg]
    """Runs an async function with a session, and empties every table afterwards."""
    engine = create_async_engine(db_url, poolclass=NullPool)

    def run(action: Callable[[AsyncSession], Awaitable[T]]) -> T:
        async def with_session() -> T:
            async with AsyncSession(engine, expire_on_commit=False) as session:
                return await action(session)

        return asyncio.run(with_session())

    async def clear(session: AsyncSession) -> None:
        tables = ", ".join(table.name for table in Base.metadata.sorted_tables)
        await session.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))
        await session.commit()

    yield run
    run(clear)


@pytest.fixture
def client(db_url: str, run_in_db: RunInDb) -> Iterator[TestClient]:  # type: ignore[type-arg]
    """A client for the API. It depends on run_in_db so that the tables get emptied."""
    # pylint: disable=unused-argument
    engine = create_async_engine(db_url, poolclass=NullPool)

    async def test_db() -> AsyncGenerator[AsyncSession, None]:
        async with AsyncSession(
            engine, expire_on_commit=False, autoflush=False
        ) as session:
            yield session

    app.dependency_overrides[get_db] = test_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def create_account(run_in_db: RunInDb) -> Callable[[str], Account]:  # type: ignore[type-arg]
    """Adds a user directly, which skips the deliberately slow password hashing."""

    def create(username: str) -> Account:
        async def add(session: AsyncSession) -> int:
            user = User(
                username=username,
                email=f"{username}@example.com",
                hashed_password="not-a-real-hash",
            )
            session.add(user)
            await session.commit()
            return user.id

        user_id: int = run_in_db(add)
        token = JWTService.sign(user_id, username)
        return Account(user_id, {"Authorization": f"Bearer {token}"})

    return create


@pytest.fixture
def alice(create_account: Callable[[str], Account]) -> Account:
    return create_account("alice")


@pytest.fixture
def bob(create_account: Callable[[str], Account]) -> Account:
    return create_account("bob")


@pytest.fixture
def neighborhood_id(run_in_db: RunInDb) -> int:  # type: ignore[type-arg]
    async def add(session: AsyncSession) -> int:
        neighborhood = Neighborhood(name="Lozenec", city=City(name="Sofia"))
        session.add(neighborhood)
        await session.commit()
        return int(neighborhood.id)  # type: ignore[arg-type]

    return int(run_in_db(add))
