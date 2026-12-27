from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_db
from src.dependencies import CurrentUser
from src.schemas.common import DbId
from src.schemas.propertySchema import PropertyRead
from src.services.favoriteService import FavoriteService

# Favorites are private. The user always comes from the token, never from the URL.
router = APIRouter(prefix="/users/me/favorites", tags=["favorites"])


@router.get("/", response_model=list[PropertyRead], status_code=status.HTTP_200_OK)
async def get_favorites(current_user: CurrentUser, db: AsyncSession = Depends(get_db)):
    """Gets the favorite properties of the logged-in user."""
    return await FavoriteService(db).get_favorites(current_user.id)


@router.put("/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
async def add_favorite(
    property_id: DbId, current_user: CurrentUser, db: AsyncSession = Depends(get_db)
) -> None:
    """Adds a property to the favorites. It is safe to repeat."""
    await FavoriteService(db).add_favorite(current_user.id, property_id)


@router.delete("/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_favorite(
    property_id: DbId, current_user: CurrentUser, db: AsyncSession = Depends(get_db)
) -> None:
    """Removes a property from the favorites. It is safe to repeat."""
    await FavoriteService(db).remove_favorite(current_user.id, property_id)
