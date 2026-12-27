from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_db
from src.dependencies import CurrentUser
from src.schemas.common import DbId
from src.schemas.propertySchema import PropertyCreate, PropertyRead
from src.services.propertyService import PropertyService

# --- Configuration ---
router = APIRouter(prefix="/property", tags=["property"])


# --- API Endpoints ---
@router.post("/add", response_model=PropertyRead, status_code=status.HTTP_201_CREATED)
async def add_property(
    property: PropertyCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    """Creates a property that belongs to the logged-in user."""
    property_service = PropertyService(db)
    return await property_service.add_new_property(property, current_user.id)


@router.get("/", response_model=list[PropertyRead], status_code=status.HTTP_200_OK)
async def get_properties(db: AsyncSession = Depends(get_db)):
    """Gets all properties."""
    property_service = PropertyService(db)
    return await property_service.get_all_properties()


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
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Property with id {property_id} not found",
        )

    return db_property
