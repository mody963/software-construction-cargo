from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class ItemGroupBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=150)
    description: str = Field(min_length=1, max_length=255)


class ItemGroupResponse(ItemGroupBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime

class ItemGroupCreate(ItemGroupBase):
    pass
class ItemGroupUpdate(ItemGroupBase):
    pass