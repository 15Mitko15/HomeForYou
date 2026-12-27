import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from seed import CITIES, DEMO_LISTINGS, seed, seed_demo
from src.models.propertiesModel import Property
from tests.conftest import Account, RunInDb


@pytest.mark.usefixtures("db_url")
def test_migrations_match_the_models(alembic_config: Config) -> None:
    command.check(alembic_config)


@pytest.mark.parametrize(
    ("price", "area", "constraint"),
    [
        (0, 65, "ck_properties_price_positive"),
        (100, -1, "ck_properties_area_positive"),
    ],
)
def test_database_rejects_invalid_listings(
    run_in_db: RunInDb[None],
    alice: Account,
    neighborhood_id: int,
    price: int,
    area: int,
    constraint: str,
) -> None:
    async def add(session: AsyncSession) -> None:
        session.add(
            Property(
                description="Bypasses the API",
                price=price,
                area=area,
                neighborhood_id=neighborhood_id,
                user_id=alice.id,
            )
        )
        await session.commit()

    with pytest.raises(IntegrityError, match=constraint):
        run_in_db(add)


def test_seed_can_run_twice(run_in_db: RunInDb[None]) -> None:
    async def seed_twice(session: AsyncSession) -> None:
        neighborhoods = sum(len(names) for names in CITIES.values())
        assert await seed(session) == (len(CITIES), neighborhoods)
        assert await seed_demo(session) == len(DEMO_LISTINGS)

        assert await seed(session) == (0, 0)
        assert await seed_demo(session) == 0
        count = await session.scalar(select(func.count()).select_from(Property))
        assert count == len(DEMO_LISTINGS)

    run_in_db(seed_twice)
