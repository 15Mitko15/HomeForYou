"""Fill the database with cities and neighborhoods.

Run it with `python seed.py` after the migrations. It only adds rows that are
missing, so it is safe to run more than once.

`python seed.py --demo` also adds a demo user with a few listings. The password
is public, so only use it on your own machine.
"""

import argparse
import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import AsyncSessionLocal, engine
from src.models.citiesModel import City
from src.models.neighborhoodsModel import Neighborhood
from src.models.propertiesModel import Property
from src.services.userService import UserService

CITIES: dict[str, list[str]] = {
    "Sofia": [
        "Krasno Selo",
        "Lozenec",
        "Mladost",
        "Ovcha Kupel",
        "Studentski",
        "Vitosha",
    ],
    "Plovdiv": ["Kapana", "Karshiyaka", "Kyuchuk Paris", "Smirnenski", "Trakia"],
    "Varna": ["Asparuhovo", "Chayka", "Levski", "Vinitsa", "Vladislavovo"],
    "Burgas": ["Izgrev", "Lazur", "Meden Rudnik", "Sarafovo", "Slaveykov"],
    "Stara Zagora": ["Kazanski", "Samara", "Zheleznik"],
    "Ruse": ["Charodeyka", "Druzhba", "Vazrazhdane", "Zdravets"],
    "Vidin": ["Kaleto", "Krum Bachvarov", "Stroitel"],
}

DEMO_USERNAME = "demo"
DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "demo-password"

# description, price, area, city, neighborhood
DEMO_LISTINGS = [
    ("Bright two-bedroom flat next to South Park", 245_000, 92, "Sofia", "Lozenec"),
    ("Studio close to the university", 98_000, 41, "Sofia", "Studentski"),
    ("Family flat with a view of Vitosha", 189_000, 104, "Sofia", "Mladost"),
    ("Restored apartment in the old crafts quarter", 156_000, 68, "Plovdiv", "Kapana"),
    ("Sea-view flat, ten minutes from the beach", 172_000, 77, "Varna", "Chayka"),
    ("Quiet one-bedroom near the Sea Garden", 121_000, 58, "Burgas", "Lazur"),
]


async def seed(db: AsyncSession) -> tuple[int, int]:
    """Add the missing rows and return how many cities and neighborhoods were added."""
    cities_added = neighborhoods_added = 0

    for city_name, neighborhood_names in CITIES.items():
        city = (
            await db.execute(select(City).filter(City.name == city_name))
        ).scalar_one_or_none()
        if city is None:
            city = City(name=city_name)
            db.add(city)
            await db.flush()
            cities_added += 1

        existing: set[str] = set(
            (
                await db.execute(
                    select(Neighborhood.name).filter(Neighborhood.city_id == city.id)
                )
            ).scalars()
        )
        for name in neighborhood_names:
            if name not in existing:
                db.add(Neighborhood(name=name, city_id=city.id))
                neighborhoods_added += 1

    await db.commit()
    return cities_added, neighborhoods_added


async def seed_demo(db: AsyncSession) -> int:
    """Add the demo user and listings, unless they exist. Returns the listings added."""
    users = UserService(db)
    if await users.find_by_email(DEMO_EMAIL):
        return 0
    user = await users.register(DEMO_USERNAME, DEMO_EMAIL, DEMO_PASSWORD)

    for description, price, area, city, neighborhood in DEMO_LISTINGS:
        neighborhood_id: int = (
            await db.execute(
                select(Neighborhood.id)
                .join(City)
                .filter(City.name == city, Neighborhood.name == neighborhood)
            )
        ).scalar_one()
        db.add(
            Property(
                description=description,
                price=price,
                area=area,
                neighborhood_id=neighborhood_id,
                user_id=user.id,
            )
        )

    await db.commit()
    return len(DEMO_LISTINGS)


async def main(demo: bool) -> None:
    async with AsyncSessionLocal() as db:
        cities, neighborhoods = await seed(db)
        listings = await seed_demo(db) if demo else 0
    await engine.dispose()
    print(
        f"Added {cities} cities, {neighborhoods} neighborhoods"
        f" and {listings} demo listings."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fill the database with seed data.")
    parser.add_argument(
        "--demo", action="store_true", help="also add a demo user with listings"
    )
    asyncio.run(main(parser.parse_args().demo))
