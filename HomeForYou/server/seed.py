"""Fill the database with cities and neighborhoods.

Run it with `python seed.py` after the migrations. It only adds rows that are
missing, so it is safe to run more than once.
"""

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import AsyncSessionLocal, engine
from src.models.citiesModel import City
from src.models.neighborhoodsModel import Neighborhood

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


async def main() -> None:
    async with AsyncSessionLocal() as db:
        cities, neighborhoods = await seed(db)
    await engine.dispose()
    print(f"Added {cities} cities and {neighborhoods} neighborhoods.")


if __name__ == "__main__":
    asyncio.run(main())
