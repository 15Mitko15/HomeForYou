from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from src.schemas.common import MAX_INTEGER, DbId

MAX_PRICE = 1_000_000_000
MAX_AREA = 1_000_000
MAX_PAGE_SIZE = 100


class PropertyWrite(BaseModel):
    """What a user sends to create a property, or to replace one they own."""

    description: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
    ]
    price: int = Field(ge=1, le=MAX_PRICE)
    area: int = Field(ge=1, le=MAX_AREA)
    neighborhood_id: DbId


class PropertyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    description: str
    price: int
    area: int
    neighborhood_id: int
    user_id: int


class PropertySearch(BaseModel):
    """Query parameters for searching. A filter that is left out matches everything."""

    # A misspelled filter would otherwise be ignored and return every property.
    model_config = ConfigDict(extra="forbid")

    city_id: DbId | None = None
    neighborhood_id: DbId | None = None
    min_price: int | None = Field(default=None, ge=0, le=MAX_INTEGER)
    max_price: int | None = Field(default=None, ge=0, le=MAX_INTEGER)
    min_area: int | None = Field(default=None, ge=0, le=MAX_INTEGER)
    max_area: int | None = Field(default=None, ge=0, le=MAX_INTEGER)
    page: int = Field(default=1, ge=1, le=MAX_INTEGER)
    page_size: int = Field(default=20, ge=1, le=MAX_PAGE_SIZE)


class PropertyPage(BaseModel):
    """One page of results. `total` counts the matches on every page."""

    items: list[PropertyRead]
    total: int
    page: int
    page_size: int
