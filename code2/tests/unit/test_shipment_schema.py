import pytest
from pydantic import ValidationError

from api.models.shipment import ShipmentStatus
from api.schemas.shipment import ShipmentCreate, ShipmentUpdate, ShipmentItemCreate, ShipmentItemsUpdate, ShipmentOrderUpdate


@pytest.fixture
def valid_shipment_data():
    return {
        "reference": "SHP-TEST-001",
        "order_id": 157,
        "shipment_date": "2024-06-10T04:09:50Z",
        "shipment_type": "Outgoing",
        "shipment_status": "Scheduled",
        "carrier_name": "DHL",
        "shipping_method": "Express",
        "payment_type": "Automated"
    }

def test_valid_shipment(valid_shipment_data):
    shipment = ShipmentCreate(**valid_shipment_data)

    assert shipment.reference == "SHP-TEST-001"
    assert shipment.order_id == 157
    assert shipment.shipment_status == ShipmentStatus.SCHEDULED

@pytest.mark.parametrize("field, value", [
    ("reference", ""),
    ("reference", "   "),
    ("reference", "a" * 101),
    ("order_id", 0),
    ("order_id", -1),
    ("order_id", "invalid"),
    ("shipment_type", ""),
    ("shipment_type", "a" * 51),
    ("shipment_status", "Invalid"),
    ("carrier_name", ""),
    ("carrier_name", "a" * 151),
    ("shipping_method", ""),
    ("shipping_method", "a" * 51),
    ("payment_type", ""),
    ("payment_type", "a" * 51),
    ("shipment_date", "invalid"),
    ("shipment_date", "2024-06-10T04:09:50")
])
def test_invalid_shipment_fields(valid_shipment_data, field, value):
    valid_shipment_data[field] = value

    with pytest.raises(ValidationError):
        ShipmentCreate(**valid_shipment_data)

    # Dmv parametrize testen we meerdere ongeldige waardes zonder voor elke waarde een aparte test te schrijven.


@pytest.mark.parametrize("field", [
    "reference",
    "order_id",
    "shipment_type",
    "shipping_method",
    "payment_type"
])
def test_missing_required_field(valid_shipment_data, field):
    del valid_shipment_data[field]

    with pytest.raises(ValidationError):
        ShipmentCreate(**valid_shipment_data)

@pytest.mark.parametrize("field", [
    "shipment_date",
    "carrier_name"
])
def test_optional_shipment_fields(valid_shipment_data, field):
    del valid_shipment_data[field]

    shipment = ShipmentCreate(**valid_shipment_data)

    assert getattr(shipment, field) is None

def test_default_shipment_status(valid_shipment_data):
    del valid_shipment_data["shipment_status"]

    shipment = ShipmentCreate(**valid_shipment_data)

    assert shipment.shipment_status == ShipmentStatus.SCHEDULED

@pytest.mark.parametrize("status", [
    ShipmentStatus.TRANSIT,
    ShipmentStatus.DELIVERED,
    ShipmentStatus.CANCELLED
])
def test_invalid_initial_shipment_status(valid_shipment_data, status):
    valid_shipment_data["shipment_status"] = status

    with pytest.raises(ValidationError):
        ShipmentCreate(**valid_shipment_data)


@pytest.mark.parametrize("status", [
    ShipmentStatus.SCHEDULED,
    ShipmentStatus.TRANSIT,
    ShipmentStatus.DELIVERED,
    ShipmentStatus.CANCELLED
])
def test_valid_shipment_update_status(valid_shipment_data, status):
    valid_shipment_data["shipment_status"] = status

    shipment = ShipmentUpdate(**valid_shipment_data)

    assert shipment.shipment_status == status


#shipmentItem
def test_valid_shipment_item():
    item = ShipmentItemCreate(item_id=12, amount=100)

    assert item.item_id == 12
    assert item.amount == 100

@pytest.mark.parametrize("field, value", [
    ("item_id", 0),
    ("item_id", -1),
    ("item_id", "invalid"),
    ("amount", 0),
    ("amount", -1),
    ("amount", "invalid"),
    ("amount", 1.5)
])
def test_invalid_shipment_item_fields(field, value):
    data = {"item_id": 12, "amount": 100}
    data[field] = value

    with pytest.raises(ValidationError):
        ShipmentItemCreate(**data)


@pytest.mark.parametrize("field", [
    "item_id",
    "amount"
])
def test_missing_shipment_item_field(field):
    data = {"item_id": 12, "amount": 100}
    del data[field]

    with pytest.raises(ValidationError):
        ShipmentItemCreate(**data)


def test_valid_shipment_items_update():
    data = ShipmentItemsUpdate(items=[
        ShipmentItemCreate(item_id=12, amount=100),
        ShipmentItemCreate(item_id=25, amount=50)
    ])

    assert len(data.items) == 2
    assert data.items[0].item_id == 12
    assert data.items[1].amount == 50

def test_duplicate_shipment_items():
    with pytest.raises(ValidationError, match="Duplicate item IDs are not allowed"):
        ShipmentItemsUpdate(items=[
            ShipmentItemCreate(item_id=12, amount=100),
            ShipmentItemCreate(item_id=12, amount=50)
        ])

    # Met match controleren we ook of de juiste foutmelding word teruggegeven.


def test_empty_shipment_items():
    data = ShipmentItemsUpdate(items=[])

    assert data.items == []


def test_missing_shipment_items():
    with pytest.raises(ValidationError):
        ShipmentItemsUpdate.model_validate({})


# shipment orders

def test_valid_shipment_order_update():
    data = ShipmentOrderUpdate(order_id=157)

    assert data.order_id == 157

@pytest.mark.parametrize("order_id", [
    0,
    -1,
    "invalid",
    None,
    1.5
])
def test_invalid_shipment_order_id(order_id):
    with pytest.raises(ValidationError):
        ShipmentOrderUpdate(order_id=order_id)


def test_missing_shipment_order_id():
    with pytest.raises(ValidationError):
        ShipmentOrderUpdate.model_validate({})