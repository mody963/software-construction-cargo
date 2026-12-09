from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
from api.models.shipment import ShipmentStatus


#ShipmentItem

class ShipmentItemBase(BaseModel):
    item_id: int = Field(gt=0)
    amount: int = Field(gt=0)


class ShipmentItemCreate(ShipmentItemBase):
    pass

    # Met pass nemen we alle velden en validaties over van de base class zonder iets extra toe te voegen.

class ShipmentItemResponse(ShipmentItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    shipment_id: int

    # Met from_attributes kan pydantic de gegevens direct uit onze ORM objecten halen.


class ShipmentItemsUpdate(BaseModel):
    items: list[ShipmentItemCreate]

    @field_validator("items")
    @classmethod
    def validate_unique_items(cls, value: list[ShipmentItemCreate]) -> list[ShipmentItemCreate]:
        item_ids = [item.item_id for item in value]

        if len(item_ids) != len(set(item_ids)):
            raise ValueError("Duplicate item IDs are not allowed")

        return value

        # We halen alle item ids uit de lijst en vergelijken de lengte met een set.
        # Een set bevat geen dubbele waardes dus als de lengte verschilt weten we dat er dubbele ids zijn.
        # Hierdoor hoeven we niet eerst naar de db om dit te controleren.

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

    @field_validator("shipment_date")
    @classmethod
    def validate_shipment_date(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.utcoffset() is None:
            raise ValueError("Shipment date must contain timezone information")

        return value

        # De datum mag None zijn omdat een shipment nog niet ingepland hoeft te zijn.
        # Als er wel een datum is controleren we met utcoffset of deze een tijdzone bevat.
        # Dit doen we zodat er geen verwaring ontstaat tussen verschillende tijdzones.

class ShipmentCreate(ShipmentBase):
    shipment_status: ShipmentStatus = ShipmentStatus.SCHEDULED

    @field_validator("shipment_status")
    @classmethod
    def validate_initial_status(cls, value: ShipmentStatus) -> ShipmentStatus:
        if value != ShipmentStatus.SCHEDULED:
            raise ValueError("New shipments must have the Scheduled status")

        return value

        # Een nieuwe shipment moet altijd beginnen met Scheduled.
        # De default geeft deze status mee als er geen status word opgegeven.
        # De validator voorkomt dat iemand alsnog een andere status meegeeft.

class ShipmentUpdate(ShipmentBase):
    pass

class ShipmentResponse(ShipmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    items: list[ShipmentItemResponse]

    # De id en timestamps worden door de db gegenereerd en hoeven daarom alleen in de response.
    # Dmv de ORM relatie kunnen we met items alle gekoppelde shipment items ophalen.
    # Pydantic zet deze vervolgens om naar een lijst van ShipmentItemResponse schemas.


class ShipmentOrderUpdate(BaseModel):
    order_id: int = Field(gt=0)

    # Hier controleren we alleen of het order id geldig is qua datatype en waarde.
    # Of de order echt bestaat en gekoppeld mag worden controleren we later in de service.