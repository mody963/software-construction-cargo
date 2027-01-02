import pytest
from pydantic import ValidationError
from api.schemas.item_group import ItemGroupCreate


@pytest.fixture
def valid_item_group_data():
    return {"name": "Vers", "description": "Temperature/handling regime: Vers"}


def test_valid_item_group(valid_item_group_data):
    item_group = ItemGroupCreate(**valid_item_group_data)

    assert item_group.name == "Vers"
    assert item_group.description == "Temperature/handling regime: Vers"


@pytest.mark.parametrize("field, value", [
    ("name", ""),
    ("name", "   "),
    ("name", "a" * 151),
    ("name", None),
    ("description", ""),
    ("description", "   "),
    ("description", "a" * 256),
    ("description", None),
])
def test_invalid_item_group_fields(valid_item_group_data, field, value):
    valid_item_group_data[field] = value

    with pytest.raises(ValidationError):
        ItemGroupCreate(**valid_item_group_data)


@pytest.mark.parametrize("field", ["name", "description"])
def test_missing_required_field(valid_item_group_data, field):
    del valid_item_group_data[field]

    with pytest.raises(ValidationError):
        ItemGroupCreate(**valid_item_group_data)