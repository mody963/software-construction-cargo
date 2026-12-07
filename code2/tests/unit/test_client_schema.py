import pytest
from pydantic import ValidationError

from api.schemas.client import ClientCreate


@pytest.fixture
def valid_client_data():
    return {
        "name": "Test Client",
        "address": "Teststraat 10",
        "city": "Rotterdam",
        "zip_code": "3011 AA",
        "province": "Zuid-Holland",
        "country": "Netherlands",
        "contact_name": "Test Manager",
        "contact_phone": "0612345678",
        "contact_email": "test@example.com"
    }


def test_valid_client(valid_client_data):
    client = ClientCreate(**valid_client_data)

    assert client.name == "Test Client"
    assert client.city == "Rotterdam"


@pytest.mark.parametrize("field, value", [
    ("name", ""),
    ("name", "   "),
    ("address", "   "),
    ("city", ""),
    ("zip_code", ""),
    ("contact_email", "abcdef"),
    ("contact_email", "manager@"),
    ("contact_phone", "abcdef"),
    ("contact_phone", "++++++"),
    ("contact_phone", "123"),])



def test_invalid_client_fields(valid_client_data, field, value):
    valid_client_data[field] = value

    with pytest.raises(ValidationError):
        ClientCreate(**valid_client_data)


@pytest.mark.parametrize("field", [
    "name",
    "address",
    "city",
    "zip_code",
    "province",
    "country",
    "contact_name",
    "contact_phone",
    "contact_email"])
def test_missing_required_field(valid_client_data, field):
    del valid_client_data[field]

    with pytest.raises(ValidationError):
        ClientCreate(**valid_client_data)