# Basisklasse voor Pydantic-schemas en Extra validatieregels toevoegen aan properties
from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator
from datetime import datetime


class SupplierBase(BaseModel):
    # Pydantic verwijdert automatisch spaties aan het begin en einde van strings voordat de lengtevalidatie wordt uitgevoerd.
    model_config = ConfigDict(str_strip_whitespace=True)

    # Dit is een regular expression (regex). string,begin,geen whitespaceteken, 1 ofmeer tekens, einde string
    code: str = Field(min_length=1, max_length=50, pattern=r"^\S+$")
    name: str = Field(min_length=1, max_length=150)
    address: str = Field(min_length=1, max_length=255)
    city: str = Field(min_length=1, max_length=100)
    zip_code: str = Field(min_length=1, max_length=30)
    province: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=100)
    contact_name: str = Field(min_length=1, max_length=150)
    # cijfers, +, koppelteken, haakjes, . spatie, 1ofmeertekens teogestaan.
    phone_number: str = Field(
        min_length=6, max_length=50, pattern=r"^[0-9+\-(). ]+$")
    reference: str = Field(max_length=150)
    # geen id, created_at of updated_at toe aan SupplierBase. Deze worden namelijk automatisch gegenereerd bij het opslaan van een supplier.

    # vertelt Pydantic voor welke property deze validatiefunctie geldt.
    @field_validator("contact_phone")
    @classmethod  # maakt de functie een methode van de class.
    def validate_phone(cls, value: str) -> str:
        digits = sum(char.isdigit() for char in value)

        if digits < 6:
            raise ValueError("Phone number must contain at least 6 digits")

        return value


class SupplierCreate(SupplierBase):  # erft alles van supplierBase drm pass
    pass


class SupplierResponse(SupplierBase):
    # Pydantic kan ook gegevens uit objecten lezen, zoals onze SQLAlchemy Supplier-objecten.
    model_config = ConfigDict(from_attributes=True)
    # hierdoor kunnen we een Supplier-object uit de database easy omzetten naar een API-response.
    id: int
    created_at: datetime
    updated_at: datetime


class SupplierUpdate(SupplierBase):
    pass
