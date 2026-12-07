from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
from api.models.shipment import ShipmentStatus


#ShipmentItem

class ShipmentItemBase(BaseModel):
    item_id: int = Field(gt=0)
    amount: int = Field(gt=0)

class ShipmentItemCreate(ShipmentItemBase):
    pass

class ShipmentItemResponse(ShipmentItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    shipment_id: int


class ShipmentItemsUpdate(BaseModel):
    items: list[ShipmentItemCreate]


# Shipment

class ShipmentBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    reference: str = Field(min_length=1, max_length=100)
    order_id: int = Field(gt=0)
    shipment_date: datetime | None = None
    shipment_type: str = Field(min_length=1, max_length=50)
    shipment_status: ShipmentStatus
    carrier_name: str | None = Field(default=None, min_length=1, max_length=150)
    shipping_method: str = Field(min_length=1, max_length=50)
    payment_type: str = Field(min_length=1, max_length=50)

class ShipmentCreate(ShipmentBase):
    shipment_status: ShipmentStatus = ShipmentStatus.SCHEDULED

class ShipmentUpdate(ShipmentBase):
    pass

class ShipmentResponse(ShipmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    items: list[ShipmentItemResponse]


class ShipmentOrderUpdate(BaseModel):
    order_id: int = Field(gt=0)
