"""Service for handling neighborhood-related operations."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.citiesModel import City
from src.models.neighborhoodsModel import Neighborhood


class NeighborhoodService:
    """Service class for handling neighborhood-related operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_neighborhoods(self) -> list[Neighborhood]:
        """Get all neighborhoods, in alphabetical order."""
        result = await self.db.execute(select(Neighborhood).order_by(Neighborhood.name))
        return list(result.scalars().all())

    async def get_neighborhood_city(self, neighborhood_id: int) -> City | None:
        """Get the city that this neighborhood is in."""
        result = await self.db.execute(
            select(City).join(Neighborhood).filter(Neighborhood.id == neighborhood_id)
        )
        return result.scalars().first()
