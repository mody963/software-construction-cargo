import pytest
from pydantic import ValidationError
from api.schemas.item_group import ItemGroupCreate
from api.schemas.item_group import ItemGroupCreate, ItemGroupUpdate, ItemGroupResponse
from datetime import datetime, timezone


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

@pytest.mark.parametrize("field, value", [
    ("name", 123),
    ("name", True),
    ("description", 123),
    ("description", False),
])
def test_invalid_item_group_types(valid_item_group_data, field, value):
    valid_item_group_data[field] = value

    with pytest.raises(ValidationError):
        ItemGroupCreate(**valid_item_group_data)


def test_maximum_field_lengths():
    item_group = ItemGroupCreate(name="a" * 150, description="a" * 255)
    assert len(item_group.name) == 150
    assert len(item_group.description) == 255


def test_strip_whitespace():
    item_group = ItemGroupCreate(name="  Vers  ", description="  Test description  ")


    assert item_group.name == "Vers"
    assert item_group.description == "Test description"


def test_valid_item_group_update(valid_item_group_data):
    item_group = ItemGroupUpdate(**valid_item_group_data)
    assert item_group.name == "Vers"
    assert item_group.description == "Temperature/handling regime: Vers"


def test_invalid_item_group_update():
    with pytest.raises(ValidationError):
        ItemGroupUpdate(name="", description="Test description")


def test_item_group_response(valid_item_group_data):
    now = datetime.now(timezone.utc)
    item_group = ItemGroupResponse(
        id=1,
        created_at=now,
        updated_at=now,
        **valid_item_group_data
    )


    assert item_group.id == 1
    assert item_group.created_at == now
    assert item_group.updated_at == now
    assert item_group.name == "Vers"