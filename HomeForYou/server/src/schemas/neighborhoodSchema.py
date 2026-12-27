from pydantic import BaseModel, ConfigDict


class NeighborhoodBase(BaseModel):
    name: str
    city_id: int


class NeighborhoodRead(NeighborhoodBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
