from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from src.schemas.common import MAX_INTEGER, DbId

MAX_PRICE = 1_000_000_000
MAX_AREA = 1_000_000
MAX_PAGE_SIZE = 100
# Counting stops here and pages end here, so no search has to visit every match.
MAX_RESULTS = 10_000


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

    @model_validator(mode="after")
    def stay_within_max_results(self) -> Self:
        if self.page * self.page_size > MAX_RESULTS:
            raise ValueError(f"Only the first {MAX_RESULTS} results can be paged")
        return self


class PropertyPage(BaseModel):
    """One page of results.

    `total` counts the matches on every page, but stops at MAX_RESULTS. Then
    `total_is_exact` is false, and there are more matches than `total` says.
    """

    items: list[PropertyRead]
    total: int
    total_is_exact: bool
    page: int
    page_size: int
