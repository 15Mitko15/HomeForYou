from pydantic import BaseModel, ConfigDict


class CityBase(BaseModel):
    name: str


class CityRead(CityBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
