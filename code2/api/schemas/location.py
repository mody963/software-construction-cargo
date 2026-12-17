from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class LocationBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    warehouse_id: int = Field(gt=0)
    code: str = Field(min_length=1, max_length=50, pattern=r"^\S+$")
    name: str = Field(min_length=1, max_length=150)


class LocationCreate(LocationBase):
    pass


class LocationUpdate(LocationBase):
    pass


class LocationResponse(LocationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime