import pytest
from pydantic import ValidationError

from api.schemas.supplier import SupplierCreate


@pytest.fixture
def valid_supplier_data():
    return {
        "code": "SP001",
        "name": "Test Supplier",
        "address": "Teststraat 10",
        "city": "Rotterdam",
        "zip_code": "3011 AA",
        "province": "Zuid-Holland",
        "country": "Netherlands",
        "contact_name": "Test Manager",
        "phone_number": "0612345678",
        "reference": "Test Company"
    }


def test_valid_supplier(valid_supplier_data):
    supplier = SupplierCreate(**valid_supplier_data)

    assert supplier.code == "SP001"
    assert supplier.name == "Test Supplier"


def test_empty_supplier_code(valid_supplier_data):
    valid_supplier_data["code"] = ""

    with pytest.raises(ValidationError):
        SupplierCreate(**valid_supplier_data)

# meerdere waardes testen door parametrize


@pytest.mark.parametrize("field, value", [
    ("name", ""),
    ("name", "   "),
    ("code", "SP 001"),
    ("address", "   "),
    ("city", ""),
    ("zip_code", ""),
    ("phone_number", "abcdef"),
    ("phone_number", "++++++"),
    ("phone_number", "123"),
])
def test_invalid_supplier_fields(valid_supplier_data, field, value):
    valid_supplier_data[field] = value

    with pytest.raises(ValidationError):
        SupplierCreate(**valid_supplier_data)


@pytest.mark.parametrize("field", [
    "code",
    "name",
    "address",
    "city",
    "zip_code",
    "province",
    "country",
    "contact_name",
    "phone_number",
    "reference"
])
def test_missing_required_field(valid_supplier_data, field):
    # Met del verwijderen we een property uit onze dictionary. biv:  gebruiker die vergeet een verplicht veld mee te sturen.
    del valid_supplier_data[field]

    with pytest.raises(ValidationError):
        SupplierCreate(**valid_supplier_data)
