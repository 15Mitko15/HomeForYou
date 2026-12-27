from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_db
from src.schemas.citySchema import CityRead
from src.schemas.neighborhoodSchema import NeighborhoodRead
from src.services.citiesService import CityService

router = APIRouter(prefix="/cities", tags=["cities"])


@router.get("/", response_model=list[CityRead], status_code=status.HTTP_200_OK)
async def get_all_cities(db: AsyncSession = Depends(get_db)):
    """Gets a list of all cities."""
    city_service = CityService(db)
    return await city_service.get_all_cities()


@router.get(
    "/{city_name}/neighborhoods",
    response_model=list[NeighborhoodRead],
    status_code=status.HTTP_200_OK,
)
async def get_neighborhoods_in_city(city_name: str, db: AsyncSession = Depends(get_db)):
    """Gets all neighborhoods within a specific city."""
    city_service = CityService(db)
    neighborhoods = await city_service.get_neighborhoods_by_city(city_name)

    if not neighborhoods:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No neighborhoods found for city '{city_name}' or city does not exist.",
        )
    return neighborhoods
