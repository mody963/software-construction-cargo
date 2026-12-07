from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator
from datetime import datetime


class ClientBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=150)
    address: str = Field(min_length=1, max_length=255)
    city: str = Field(min_length=1, max_length=100)
    zip_code: str = Field(min_length=1, max_length=30)
    province: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=100)
    contact_name: str = Field(min_length=1, max_length=150)
    contact_phone: str = Field(min_length=6,max_length=50,pattern=r"^[0-9+\-(). ]+$")
    contact_email: EmailStr = Field(max_length=150)

    @field_validator("contact_phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        digits = sum(char.isdigit() for char in value)

        if digits < 6:
            raise ValueError("Phone number must contain at least 6 digits") 

        return value


class ClientCreate(ClientBase):
    pass


class ClientResponse(ClientBase):
    model_config = ConfigDict(from_attributes=True) 
    id: int
    created_at: datetime
    updated_at: datetime  


class ClientUpdate(ClientBase):
    pass