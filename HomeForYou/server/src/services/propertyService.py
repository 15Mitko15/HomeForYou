"""Service for handling property-related operations."""

from typing import List, Optional

from sqlalchemy import ColumnElement, Select, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.errors import (
    ForbiddenError,
    PropertyNotFoundError,
    UnknownNeighborhoodError,
)
from src.models.favoritesModel import Favorite
from src.models.neighborhoodsModel import Neighborhood
from src.models.propertiesModel import Property
from src.models.usersModel import User
from src.schemas.propertySchema import MAX_RESULTS, PropertySearch, PropertyWrite


def search_filters(search: PropertySearch) -> list[ColumnElement[bool]]:
    """Turn the filters that were given into SQL conditions."""
    filters: list[ColumnElement[bool]] = []
    if search.city_id is not None:
        filters.append(
            Property.neighborhood_id.in_(
                select(Neighborhood.id).filter(Neighborhood.city_id == search.city_id)
            )
        )
    if search.neighborhood_id is not None:
        filters.append(Property.neighborhood_id == search.neighborhood_id)
    if search.min_price is not None:
        filters.append(Property.price >= search.min_price)
    if search.max_price is not None:
        filters.append(Property.price <= search.max_price)
    if search.min_area is not None:
        filters.append(Property.area >= search.min_area)
    if search.max_area is not None:
        filters.append(Property.area <= search.max_area)
    return filters


def page_query(search: PropertySearch) -> Select[Property]:
    """Select one page of matches, newest first."""
    return (
        select(Property)
        .filter(*search_filters(search))
        .order_by(Property.id.desc())
        .offset((search.page - 1) * search.page_size)
        .limit(search.page_size)
    )


def count_query(search: PropertySearch) -> Select[int]:
    """Count the matches, but stop just past MAX_RESULTS.

    An exact count has to visit every match, and that was the slowest part of
    a search. See docs/search-benchmark.md.
    """
    matches = (
        select(Property.id)
        .filter(*search_filters(search))
        .limit(MAX_RESULTS + 1)
        .subquery()
    )
    return select(func.count()).select_from(matches)


class PropertyService:
    """Service class for handling property-related operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_property_by_id(self, property_id: int) -> Optional[Property]:
        """Find a property by its ID."""
        result = await self.db.execute(
            select(Property).filter(Property.id == property_id)
        )

        return result.scalars().first()

    async def search(self, search: PropertySearch) -> tuple[list[Property], int]:
        """Get one page of matches, newest first, and how many there are.

        The count stops at MAX_RESULTS + 1, which means "more than MAX_RESULTS".
        """
        total = await self.db.scalar(count_query(search))
        result = await self.db.execute(page_query(search))
        return list(result.scalars().all()), total or 0

    async def get_users_that_put_property_in_favorites(
        self, property_id: int
    ) -> List[User]:
        """Get all users who have added a specific property to their favorites."""
        result = await self.db.execute(
            select(User)
            .join(Favorite, Favorite.user_id == User.id)
            .filter(Favorite.property_id == property_id)
        )
        return list(result.scalars().all())

    async def get_property_owner(self, property_id: int) -> Optional[User]:
        """Get the owner of a specific property."""
        prop = await self.get_property_by_id(property_id)

        if not prop:
            return None

        result = await self.db.execute(select(User).filter(User.id == prop.user_id))
        return result.scalars().first()

    async def add_new_property(
        self,
        property_data: PropertyWrite,
        owner_id: int,
    ) -> Property:
        """Add a new property to the database."""
        new_property = Property(
            **property_data.model_dump(),
            user_id=owner_id,
        )
        self.db.add(new_property)
        await self._commit()

        return new_property

    async def update_property(
        self, property_id: int, property_data: PropertyWrite, user_id: int
    ) -> Property:
        """Replace the details of a property, if the user owns it."""
        db_property = await self._get_owned_property(property_id, user_id)
        for field, value in property_data.model_dump().items():
            setattr(db_property, field, value)
        await self._commit()

        return db_property

    async def delete_property(self, property_id: int, user_id: int) -> None:
        """Delete a property and its favorites, if the user owns it."""
        db_property = await self._get_owned_property(property_id, user_id)
        await self.db.delete(db_property)
        await self.db.commit()

    async def _get_owned_property(self, property_id: int, user_id: int) -> Property:
        """Find a property that the user is about to change.

        The row stays locked until the commit, so it cannot be deleted in between.
        """
        db_property = await self.db.scalar(
            select(Property).filter(Property.id == property_id).with_for_update()
        )
        if db_property is None:
            raise PropertyNotFoundError(property_id)
        if db_property.user_id != user_id:
            raise ForbiddenError("Only the owner can change this property.")

        return db_property

    async def _commit(self) -> None:
        try:
            await self.db.commit()
        except IntegrityError as e:
            await self.db.rollback()
            if "properties_neighborhood_id_fkey" in str(e.orig):
                raise UnknownNeighborhoodError() from e
            raise
