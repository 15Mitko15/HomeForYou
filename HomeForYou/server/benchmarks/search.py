"""Measure the property search with a million listings, before and after the indexes.

Run it from the server folder with `python -m benchmarks.search`. It starts its own
PostgreSQL in Docker, so it never touches your database, and writes the results to
docs/search-benchmark.md.
"""

import asyncio
import os
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# The app reads its settings on import. These are replaced once PostgreSQL runs.
os.environ["DB_URL"] = "postgresql+asyncpg://unused:unused@127.0.0.1:1/unused"
os.environ["JWT_SECRET"] = "only-for-the-benchmark-0123456789"

# pylint: disable=wrong-import-position
from alembic import command
from alembic.config import Config
from sqlalchemy import Select, func, select, text
from sqlalchemy.dialects import postgresql
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession, create_async_engine
from testcontainers.community.postgres import PostgresContainer

from seed import CITIES, seed
from src.config import settings
from src.models.propertiesModel import Property
from src.schemas.propertySchema import PropertySearch
from src.services.propertyService import count_query, page_query, search_filters

SERVER_DIR = Path(__file__).resolve().parent.parent
REPORT = SERVER_DIR.parent.parent / "docs" / "search-benchmark.md"
BEFORE_REVISION = "3f8d2b6c9e17"
LISTINGS = 1_000_000
RUNS = 7

# How the listings are spread. Real cities are uneven, and so are the query plans.
CITY_SHARE = {
    "Sofia": 0.45,
    "Plovdiv": 0.20,
    "Varna": 0.15,
    "Burgas": 0.10,
    "Stara Zagora": 0.05,
    "Ruse": 0.045,
    "Vidin": 0.005,
}

LOAD = """
INSERT INTO properties (description, price, area, neighborhood_id, user_id)
SELECT 'Listing ' || n || ' with a balcony and a view',
       (area * (700 + random() * 2300))::int, area, neighborhood_id,
       1 + (n % 1000)
FROM (
    SELECT n, (25 + 175 * power(random(), 2))::int AS area,
           (SELECT ids[1 + floor(pick * cardinality(ids))::int]
            FROM shares WHERE roll >= low AND roll < high) AS neighborhood_id
    FROM (SELECT n, random() AS roll, random() AS pick
          FROM generate_series(1, :count) AS n OFFSET 0) AS rolls
    OFFSET 0
) AS listings
"""


@dataclass(frozen=True)
class Result:
    """Median times in milliseconds, and the plans behind them."""

    page: float
    count: float
    page_plan: str
    count_plan: str

    @property
    def total(self) -> float:
        return self.page + self.count


def cases(cities: dict[str, int], neighborhood_id: int) -> dict[str, PropertySearch]:
    sofia, vidin = cities["Sofia"], cities["Vidin"]
    return {
        "No filter": PropertySearch(),
        "Big city": PropertySearch(city_id=sofia),
        "Small city": PropertySearch(city_id=vidin),
        "Big city, price range": PropertySearch(
            city_id=sofia, min_price=100_000, max_price=120_000
        ),
        "Small city, low price": PropertySearch(city_id=vidin, max_price=60_000),
        "Neighborhood, price and area": PropertySearch(
            neighborhood_id=neighborhood_id, max_price=60_000, min_area=60
        ),
        "Low price": PropertySearch(max_price=19_000),
        "Large area": PropertySearch(min_area=199),
        "No match": PropertySearch(max_price=100),
        "Last page allowed": PropertySearch(page=500),
    }


def exact_count_query(search: PropertySearch) -> Select[int]:
    """The count as it was before this change."""
    return select(func.count()).select_from(Property).filter(*search_filters(search))


async def explain(db: AsyncConnection, statement: Select[Any]) -> tuple[float, str]:
    """Return the median execution time and the query plan."""
    sql = statement.compile(
        dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
    )
    times: list[float] = []
    plan = ""
    # The first run only warms up the cache.
    for _ in range(RUNS + 1):
        rows = await db.exec_driver_sql(
            f"EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF) {sql}"
        )
        lines = [row[0] for row in rows]
        plan = "\n".join(lines)
        times.append(float(lines[-1].removeprefix("Execution Time: ").split()[0]))
    return statistics.median(times[1:]), plan


async def measure_searches(
    db: AsyncConnection, searches: dict[str, PropertySearch], capped: bool
) -> dict[str, Result]:
    results = {}
    for name, search in searches.items():
        count = count_query(search) if capped else exact_count_query(search)
        page_time, page_plan = await explain(db, page_query(search))
        count_time, count_plan = await explain(db, count)
        results[name] = Result(page_time, count_time, page_plan, count_plan)
    return results


async def measure_write(db: AsyncConnection, statement: str) -> float:
    """Return the median time of a write, which is always rolled back."""
    times = []
    for _ in range(RUNS + 1):
        async with db.begin_nested() as savepoint:
            rows = await db.exec_driver_sql(f"EXPLAIN (ANALYZE) {statement}")
            last = [row[0] for row in rows][-1]
            times.append(float(last.removeprefix("Execution Time: ").split()[0]))
            await savepoint.rollback()
    return statistics.median(times[1:])


async def measure_writes(db: AsyncConnection) -> dict[str, float]:
    return {
        "Add 1,000 listings": await measure_write(
            db,
            "INSERT INTO properties"
            " (description, price, area, neighborhood_id, user_id)"
            " SELECT description, price, area, neighborhood_id, user_id"
            " FROM properties WHERE id <= 1000",
        ),
        "Delete one listing": await measure_write(
            db, "DELETE FROM properties WHERE id = 500000"
        ),
    }


async def load(db: AsyncConnection) -> None:
    """Add a million listings and a million favorites. The seed makes it repeatable."""
    await db.execute(text("SELECT setseed(0.42)"))
    await db.execute(
        text(
            "INSERT INTO users (username, email, hashed_password)"
            " SELECT 'user' || n, 'user' || n || '@example.com', 'x'"
            " FROM generate_series(1, 1000) AS n"
        )
    )
    await db.execute(
        text("CREATE TEMP TABLE shares (low float, high float, ids int[])")
    )
    low = 0.0
    for city, share in CITY_SHARE.items():
        # The last range ends at 2, so rounding can never leave a gap below 1.
        high = 2.0 if city == list(CITY_SHARE)[-1] else low + share
        await db.execute(
            text(
                "INSERT INTO shares SELECT :low, :high, array_agg(n.id ORDER BY n.id)"
                " FROM neighborhoods n JOIN cities c ON c.id = n.city_id"
                " WHERE c.name = :city"
            ),
            {"low": low, "high": high, "city": city},
        )
        low = high
    await db.execute(text(LOAD), {"count": LISTINGS})
    await db.execute(
        text(
            "INSERT INTO favorites (user_id, property_id)"
            " SELECT 1 + (n % 1000), n FROM generate_series(1, :count) AS n"
        ),
        {"count": LISTINGS},
    )
    await db.commit()


async def vacuum(db: AsyncConnection) -> None:
    autocommit = await db.execution_options(isolation_level="AUTOCOMMIT")
    await autocommit.exec_driver_sql("VACUUM ANALYZE")


async def measure(
    prepare: bool,
) -> tuple[dict[str, Result], dict[str, float], list[tuple[str, str]]]:
    """Measure the current schema. `prepare` loads the data and uses the old count."""
    engine = create_async_engine(settings.db_url)
    if prepare:
        async with AsyncSession(engine) as session:
            await seed(session)
        async with engine.connect() as db:
            await load(db)
    async with engine.connect() as db:
        await vacuum(db)
    async with engine.connect() as db:
        rows = await db.execute(text("SELECT name, id FROM cities"))
        cities = {row.name: row.id for row in rows}
        neighborhood_id = await db.scalar(
            text("SELECT id FROM neighborhoods WHERE name = :name"),
            {"name": CITIES["Vidin"][1]},
        )
        searches = await measure_searches(
            db, cases(cities, neighborhood_id or 0), capped=not prepare
        )
        writes = await measure_writes(db)
        sizes = await db.execute(
            text(
                "SELECT indexrelname, pg_size_pretty(pg_relation_size(indexrelid))"
                " FROM pg_stat_user_indexes WHERE indexrelname LIKE 'ix_%'"
                " ORDER BY indexrelname"
            )
        )
        index_sizes = [(row[0], row[1]) for row in sizes]
    await engine.dispose()
    return searches, writes, index_sizes


def report(
    before: dict[str, Result],
    after: dict[str, Result],
    writes: tuple[dict[str, float], dict[str, float]],
    sizes: list[tuple[str, str]],
) -> str:
    """Turn the numbers into Markdown."""
    lines = [
        "| Search | Before: page | Before: count | After: page | After: count"
        " | Total |",
        "|---|--:|--:|--:|--:|--:|",
    ]
    for name, old in before.items():
        new = after[name]
        lines.append(
            f"| {name} | {old.page:.2f} | {old.count:.2f} | {new.page:.2f}"
            f" | {new.count:.2f} | {old.total:.1f} → **{new.total:.1f}** |"
        )
    lines += ["", "| Write | Before | After |", "|---|--:|--:|"]
    for name, old_time in writes[0].items():
        lines.append(f"| {name} | {old_time:.2f} | {writes[1][name]:.2f} |")
    lines += ["", "| Index | Size |", "|---|--:|"]
    lines += [f"| `{name}` | {size} |" for name, size in sizes]
    for title, old_plan, new_plan in [
        (
            "Counting the listings in a big city",
            before["Big city"].count_plan,
            after["Big city"].count_plan,
        ),
        (
            "Finding a page of rare matches",
            before["Neighborhood, price and area"].page_plan,
            after["Neighborhood, price and area"].page_plan,
        ),
    ]:
        lines += ["", f"### {title}", "", "Before:", "", "```", old_plan, "```"]
        lines += ["", "After:", "", "```", new_plan, "```"]
    return "\n".join(lines) + "\n"


def main() -> None:
    config = Config(SERVER_DIR / "alembic.ini")
    config.set_main_option("script_location", str(SERVER_DIR / "migrations"))
    with PostgresContainer("postgres:17-alpine", driver="asyncpg") as postgres:
        settings.db_url = postgres.get_connection_url()
        command.upgrade(config, BEFORE_REVISION)
        before, writes_before, _ = asyncio.run(measure(prepare=True))
        command.upgrade(config, "head")
        after, writes_after, sizes = asyncio.run(measure(prepare=False))

    results = report(before, after, (writes_before, writes_after), sizes)
    marker = "<!-- Everything below is written by benchmarks/search.py. -->\n"
    intro = REPORT.read_text().split(marker)[0] if REPORT.exists() else ""
    REPORT.write_text(f"{intro}{marker}\n{results}")
    print(results)


if __name__ == "__main__":
    main()
