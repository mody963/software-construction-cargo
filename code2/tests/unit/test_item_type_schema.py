import pytest
from pydantic import ValidationError

from api.schemas.item_type import ItemTypeCreate


@pytest.fixture
def valid_item_type_data():
    return {
        "name": "Test Item_type",
        "description": "Test Description"
    }


def test_valid_item_type(valid_item_type_data):
    item_type = ItemTypeCreate(**valid_item_type_data)

    assert item_type.name == "Test Item_Type"
    assert item_type.description == "Single Test"


@pytest.mark.parametrize("field, value", [
    ("name", ""),
    ("name", "   "),
    ("description", "   "),])
def test_invalid_item_type_fields(valid_item_type_data, field, value):
    valid_item_type_data[field] = value

    with pytest.raises(ValidationError):
        ItemTypeCreate(**valid_item_type_data)


@pytest.mark.parametrize("field", [
    "name",
    "description",])
def test_missing_required_field(valid_item_type_data, field):
    del valid_item_type_data[field]

    with pytest.raises(ValidationError):
        ItemTypeCreate(**valid_item_type_data)
