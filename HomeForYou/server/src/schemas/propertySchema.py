from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from src.schemas.common import DbId


class PropertyCreate(BaseModel):
    description: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
    ]
    price: int = Field(ge=1, le=1_000_000_000)
    area: int = Field(ge=1, le=1_000_000)
    neighborhood_id: DbId


class PropertyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    description: str
    price: int
    area: int
    neighborhood_id: int
    user_id: int
