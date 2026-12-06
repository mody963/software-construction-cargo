from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator# Basisklasse voor Pydantic-schemas en Extra validatieregels toevoegen aan properties
from datetime import datetime

class WarehouseBase(BaseModel):
    #Pydantic verwijdert automatisch spaties aan het begin en einde van strings voordat de lengtevalidatie wordt uitgevoerd.
    model_config = ConfigDict(str_strip_whitespace=True)

    code: str = Field(min_length=1, max_length=50, pattern=r"^\S+$") # Dit is een regular expression (regex). string,begin,geen whitespaceteken, 1 ofmeer tekens, einde string
    name: str = Field(min_length=1, max_length=150)
    address: str = Field(min_length=1, max_length=255)
    city: str = Field(min_length=1, max_length=100)
    zip_code: str = Field(min_length=1, max_length=30)
    province: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=100)
    contact_name: str = Field(min_length=1, max_length=150)
    contact_phone: str = Field(min_length=6, max_length=50, pattern=r"^[0-9+\-(). ]+$") #cijfers, +, koppelteken, haakjes, . spatie, 1ofmeertekens teogestaan.
    contact_email: EmailStr = Field(max_length=150)
    #geen id, created_at of updated_at toe aan WarehouseBase. Deze worden namelijk automatisch gegenereerd bij het opslaan van een warehouse.
    @field_validator("contact_phone") # vertelt Pydantic voor welke property deze validatiefunctie geldt.
    @classmethod # maakt de functie een methode van de class.
    def validate_phone(cls, value: str) -> str:
        digits = sum(char.isdigit() for char in value)

        if digits < 6:
            raise ValueError("Phone number must contain at least 6 digits")

        return value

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