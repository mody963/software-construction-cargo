import pytest
from pydantic import ValidationError

from api.schemas.warehouse import WarehouseCreate

@pytest.fixture
def valid_warehouse_data():
    return {
        "code": "WH001",
        "name": "Test Warehouse",
        "address": "Teststraat 10",
        "city": "Rotterdam",
        "zip_code": "3011 AA",
        "province": "Zuid-Holland",
        "country": "Netherlands",
        "contact_name": "Test Manager",
        "contact_phone": "0612345678",
        "contact_email": "test@example.com"
    }

def test_valid_warehouse(valid_warehouse_data):
    warehouse = WarehouseCreate(**valid_warehouse_data)

    assert warehouse.code == "WH001"
    assert warehouse.name == "Test Warehouse"

def test_empty_warehouse_code(valid_warehouse_data):
    valid_warehouse_data["code"] = ""

    with pytest.raises(ValidationError):
        WarehouseCreate(**valid_warehouse_data)

# meerdere waardes testen door parametrize
@pytest.mark.parametrize("field, value", [
    ("name", ""),
    ("name", "   "),
    ("code", "WH 001"),
    ("address", "   "),
    ("city", ""),
    ("zip_code", ""),
    ("contact_email", "abcdef"),
    ("contact_email", "manager@"),
    ("contact_phone", "abcdef"),
    ("contact_phone", "++++++"),
    ("contact_phone", "123"),
])
def test_invalid_warehouse_fields(valid_warehouse_data, field, value):
    valid_warehouse_data[field] = value

    with pytest.raises(ValidationError):
        WarehouseCreate(**valid_warehouse_data)

@pytest.mark.parametrize("field", [
    "code",
    "name",
    "address",
    "city",
    "zip_code",
    "province",
    "country",
    "contact_name",
    "contact_phone",
    "contact_email"
])
def test_missing_required_field(valid_warehouse_data, field):
    del valid_warehouse_data[field] # Met del verwijderen we een property uit onze dictionary. biv:  gebruiker die vergeet een verplicht veld mee te sturen.

    with pytest.raises(ValidationError):
        WarehouseCreate(**valid_warehouse_data)