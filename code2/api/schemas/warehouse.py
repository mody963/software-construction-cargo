from pydantic import BaseModel, Field, ConfigDict # Basisklasse voor Pydantic-schemas en Extra validatieregels toevoegen aan properties
from datetime import datetime

class WarehouseBase(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    address: str = Field(min_length=1, max_length=255)
    city: str = Field(min_length=1, max_length=100)
    zip_code: str = Field(min_length=1, max_length=30)
    province: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=100)
    contact_name: str = Field(min_length=1, max_length=150)
    contact_phone: str = Field(min_length=6, max_length=50)
    contact_email: str = Field(min_length=3, max_length=150)
    #geen id, created_at of updated_at toe aan WarehouseBase. Deze worden namelijk automatisch gegenereerd bij het opslaan van een warehouse.

class WarehouseCreate(WarehouseBase): #erft alles van warehouseBase drm pass
    pass

class WarehouseResponse(WarehouseBase):
    model_config = ConfigDict(from_attributes=True) # Pydantic kan ook gegevens uit objecten lezen, zoals onze SQLAlchemy Warehouse-objecten.
    #hierdoor kunnen we een Warehouse-object uit de database easy omzetten naar een API-response.
    id: int
    created_at: datetime
    updated_at: datetime

class WarehouseUpdate(WarehouseBase):
    pass