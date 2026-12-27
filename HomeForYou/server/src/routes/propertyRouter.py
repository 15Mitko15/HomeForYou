from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_db
from src.dependencies import CurrentUser
from src.errors import PropertyNotFoundError
from src.schemas.common import DbId
from src.schemas.propertySchema import (
    MAX_RESULTS,
    PropertyPage,
    PropertyRead,
    PropertySearch,
    PropertyWrite,
)
from src.services.propertyService import PropertyService

# --- Configuration ---
router = APIRouter(prefix="/property", tags=["property"])


# --- API Endpoints ---
@router.post("/add", response_model=PropertyRead, status_code=status.HTTP_201_CREATED)
async def add_property(
    property: PropertyWrite,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    """Creates a property that belongs to the logged-in user."""
    property_service = PropertyService(db)
    return await property_service.add_new_property(property, current_user.id)


@router.get("/", response_model=PropertyPage, status_code=status.HTTP_200_OK)
async def search_properties(
    search: Annotated[PropertySearch, Query()], db: AsyncSession = Depends(get_db)
):
    """Gets one page of the properties that match every given filter, newest first."""
    items, total = await PropertyService(db).search(search)
    return {
        "items": items,
        "total": min(total, MAX_RESULTS),
        "total_is_exact": total <= MAX_RESULTS,
        "page": search.page,
        "page_size": search.page_size,
    }


@router.get(
    "/{property_id}", response_model=PropertyRead, status_code=status.HTTP_200_OK
)
async def get_property_by_id(
    property_id: DbId,
    db: AsyncSession = Depends(get_db),
):
    """Gets a specific property by its unique ID."""
    property_service = PropertyService(db)
    db_property = await property_service.get_property_by_id(property_id)

    if not db_property:
        raise PropertyNotFoundError(property_id)

    return db_property


@router.put(
    "/{property_id}", response_model=PropertyRead, status_code=status.HTTP_200_OK
)
async def update_property(
    property_id: DbId,
    property: PropertyWrite,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    """Replaces the details of a property. Only its owner can do this."""
    property_service = PropertyService(db)
    return await property_service.update_property(
        property_id, property, current_user.id
    )


@router.delete("/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_property(
    property_id: DbId,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Deletes a property. Only its owner can do this."""
    await PropertyService(db).delete_property(property_id, current_user.id)
