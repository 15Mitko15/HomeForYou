"""Service for handling city-related operations."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.citiesModel import City
from src.models.neighborhoodsModel import Neighborhood


class CityService:
    """Service class for handling city-related operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_cities(self) -> list[City]:
        """Get all cities, in alphabetical order."""
        result = await self.db.execute(select(City).order_by(City.name))
        return list(result.scalars().all())

    async def get_neighborhoods_by_city(self, city_name: str) -> list[Neighborhood]:
        """Get all neighborhoods in a specific city, in alphabetical order."""
        result = await self.db.execute(
            select(Neighborhood)
            .join(City)
            .filter(City.name == city_name)
            .order_by(Neighborhood.name)
        )
        return list(result.scalars().all())
