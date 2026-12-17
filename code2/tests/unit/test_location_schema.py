import pytest
from pydantic import ValidationError

from api.schemas.location import LocationCreate


def test_valid_location():
    location = LocationCreate(
        warehouse_id=1,
        code="LOC-001",
        name="Test Location"
    )

    assert location.warehouse_id == 1
    assert location.code == "LOC-001"


@pytest.mark.parametrize("field, value", [
    ("warehouse_id", 0),
    ("warehouse_id", -1),
    ("code", ""),
    ("code", "LOC 001"),
    ("name", ""),
    ("name", "   ")
])
def test_invalid_location_fields(field, value):
    data = {
        "warehouse_id": 1,
        "code": "LOC-001",
        "name": "Test Location"
    }

    data[field] = value

    with pytest.raises(ValidationError):
        LocationCreate(**data)