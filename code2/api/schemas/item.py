from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class ItemBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        allow_inf_nan=False
    )

    code: str = Field(min_length=1, max_length=50, pattern=r"^\S+$")
    description: str = Field(min_length=1, max_length=255)
    barcode: str = Field(min_length=1, max_length=50)
    model_number: str = Field(min_length=1, max_length=50)
    commodity_code: int
    unit_weight: float = Field(gt=0)

    item_line_id: int = Field(gt=0)
    item_group_id: int = Field(gt=0)
    item_type_id: int = Field(gt=0)

    min_purchase_qty: int = Field(gt=0)
    case_size: int = Field(gt=0)
    packaging_type: str = Field(min_length=1, max_length=50)
    order_multiple: int = Field(gt=0)

    supplier_id: int = Field(gt=0)
    supplier_sku: str = Field(min_length=1, max_length=100)


class ItemCreate(ItemBase):
    pass


class ItemUpdate(ItemBase):
    pass


class ItemResponse(ItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime