"""Service for handling a user's favorite properties."""

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.errors import PropertyNotFoundError
from src.models.favoritesModel import Favorite
from src.models.propertiesModel import Property


class FavoriteService:
    """Service class for handling a user's favorite properties."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_favorites(self, user_id: int) -> list[Property]:
        """Get the user's favorite properties, the last added first."""
        result = await self.db.execute(
            select(Property)
            .join(Favorite)
            .filter(Favorite.user_id == user_id)
            .order_by(Favorite.id.desc())
        )
        return list(result.scalars().all())

    async def add_favorite(self, user_id: int, property_id: int) -> None:
        """Add a favorite. Adding one that already exists changes nothing."""
        try:
            await self.db.execute(
                insert(Favorite)
                .values(user_id=user_id, property_id=property_id)
                .on_conflict_do_nothing()
            )
            await self.db.commit()
        except IntegrityError as e:
            await self.db.rollback()
            if "favorites_property_id_fkey" in str(e.orig):
                raise PropertyNotFoundError(property_id) from e
            raise

    async def remove_favorite(self, user_id: int, property_id: int) -> None:
        """Remove a favorite. Removing one that does not exist changes nothing."""
        await self.db.execute(
            delete(Favorite).filter(
                Favorite.user_id == user_id, Favorite.property_id == property_id
            )
        )
        await self.db.commit()
