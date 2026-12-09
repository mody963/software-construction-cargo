import pytest
from unittest.mock import Mock
from sqlalchemy.exc import IntegrityError

from datetime import datetime, timezone, timedelta
from api.models.shipment import Shipment, ShipmentStatus
from api.models.shipment_items import ShipmentItem
from api.repositories.shipment import ShipmentRepository
from api.services.shipment import ShipmentService
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from api.schemas.shipment import ShipmentCreate, ShipmentUpdate, ShipmentItemsUpdate, ShipmentItemCreate, ShipmentOrderUpdate

@pytest.fixture
def valid_data():
    return ShipmentCreate(
        reference="SHP-TEST-001",
        order_id=157,
        shipment_type="Outgoing",
        shipment_status=ShipmentStatus.SCHEDULED,
        carrier_name="DHL",
        shipping_method="Express",
        payment_type="Automated"
    )


@pytest.fixture
def repository():
    return Mock(spec=ShipmentRepository)


@pytest.fixture
def service(repository):
    return ShipmentService(repository)

def test_get_all_shipments(service, repository):
    shipments = [
        Shipment(id=1, reference="SHP001"),
        Shipment(id=2, reference="SHP002")
    ]

    repository.get_all.return_value = shipments

    result = service.get_all()

    assert result == shipments
    repository.get_all.assert_called_once_with(None)

    # De mock geeft onze eigen testdata terug ipv data uit PostgreSQL.


def test_get_all_shipments_empty(service, repository):
    repository.get_all.return_value = []

    result = service.get_all()

    assert result == []
    repository.get_all.assert_called_once_with(None)


@pytest.mark.parametrize("status", [
    ShipmentStatus.SCHEDULED,
    ShipmentStatus.TRANSIT,
    ShipmentStatus.DELIVERED,
    ShipmentStatus.CANCELLED
])
def test_get_shipments_by_status(service, repository, status):
    shipments = [
        Shipment(id=1, reference="SHP001", shipment_status=status)
    ]

    repository.get_all.return_value = shipments

    result = service.get_all(status)

    assert result == shipments
    repository.get_all.assert_called_once_with(status)

    # We testen of de service de juiste status doorgeeft aan de repository.


def test_get_existing_shipment(service, repository):
    shipment = Shipment(id=101, reference="SHP-000101")

    repository.get_by_id.return_value = shipment

    result = service.get_by_id(101)

    assert result == shipment
    repository.get_by_id.assert_called_once_with(101)

def test_get_nonexistent_shipment(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException, match="Shipment not found"):
        service.get_by_id(999999)

    repository.get_by_id.assert_called_once_with(999999)


def test_create_shipment(service, repository, valid_data):
    repository.get_by_reference.return_value = None
    repository.create.side_effect = lambda shipment: shipment

    result = service.create(valid_data)

    assert result.reference == "SHP-TEST-001"
    assert result.order_id == 157
    assert result.shipment_status == ShipmentStatus.SCHEDULED

    repository.get_by_reference.assert_called_once_with(valid_data.reference)
    repository.create.assert_called_once()
    repository.commit.assert_called_once()
    repository.rollback.assert_not_called()


def test_create_duplicate_reference(service, repository, valid_data):
    repository.get_by_reference.return_value = Shipment(id=1, reference="SHP-TEST-001")

    with pytest.raises(ConflictException, match="Shipment reference already exists"):
        service.create(valid_data)

    repository.create.assert_not_called()
    repository.commit.assert_not_called()


def test_create_rollback(service, repository, valid_data):
    repository.get_by_reference.return_value = None

    repository.create.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    with pytest.raises(ConflictException):
        service.create(valid_data)

    repository.rollback.assert_called_once()
    repository.commit.assert_not_called()

    # We simuleren een databaseconflict en controleren of de wijzigingen worden teruggedraaid.


def test_create_unexpected_error(service, repository, valid_data):
    repository.get_by_reference.return_value = None
    repository.create.side_effect = RuntimeError("Unexpected error")

    with pytest.raises(RuntimeError, match="Unexpected error"):
        service.create(valid_data)

    repository.rollback.assert_called_once()
    repository.commit.assert_not_called()


def test_create_commit_error(service, repository, valid_data):
    repository.get_by_reference.return_value = None
    repository.create.side_effect = lambda shipment: shipment
    repository.commit.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    with pytest.raises(ConflictException):
        service.create(valid_data)

    repository.create.assert_called_once()
    repository.commit.assert_called_once()
    repository.rollback.assert_called_once()


def test_update_shipment(service, repository, valid_data):
    shipment = Shipment(id=1, **valid_data.model_dump())

    repository.get_by_id.return_value = shipment
    repository.get_by_reference.return_value = shipment
    repository.update.return_value = shipment

    data = ShipmentUpdate(**valid_data.model_dump())
    data.carrier_name = "PostNL"

    result = service.update(1, data)

    assert result.carrier_name == "PostNL"
    assert result.reference == "SHP-TEST-001"

    repository.update.assert_called_once_with(shipment)
    repository.commit.assert_called_once()
    repository.rollback.assert_not_called()


def test_update_duplicate_reference(service, repository, valid_data):
    shipment = Shipment(id=1, **valid_data.model_dump())

    repository.get_by_id.return_value = shipment
    repository.get_by_reference.return_value = Shipment(id=2, reference="SHP002")

    data = ShipmentUpdate(**valid_data.model_dump())
    data.reference = "SHP002"

    with pytest.raises(ConflictException, match="Shipment reference already exists"):
        service.update(1, data)

    repository.update.assert_not_called()
    repository.commit.assert_not_called()


def test_update_nonexistent_shipment(service, repository, valid_data):
    repository.get_by_id.return_value = None

    data = ShipmentUpdate(**valid_data.model_dump())

    with pytest.raises(NotFoundException):
        service.update(999999, data)

    repository.update.assert_not_called()
    repository.commit.assert_not_called()

def test_update_delivered_shipment(service, repository, valid_data):
    shipment = Shipment(id=1, **valid_data.model_dump())
    shipment.shipment_status = ShipmentStatus.DELIVERED

    repository.get_by_id.return_value = shipment

    data = ShipmentUpdate(**valid_data.model_dump())

    with pytest.raises(ConflictException, match="Delivered shipments cannot be updated"):
        service.update(1, data)

    repository.update.assert_not_called()
    repository.commit.assert_not_called()


def test_update_invalid_status_transition(service, repository, valid_data):
    shipment = Shipment(id=1, **valid_data.model_dump())

    repository.get_by_id.return_value = shipment

    data = ShipmentUpdate(**valid_data.model_dump())
    data.shipment_status = ShipmentStatus.DELIVERED

    with pytest.raises(ConflictException, match="Invalid shipment status transition"):
        service.update(1, data)

    repository.update.assert_not_called()
    repository.commit.assert_not_called()

def test_update_order_with_existing_items(service, repository, valid_data):
    shipment = Shipment(id=1, **valid_data.model_dump())
    shipment.items.append(ShipmentItem(item_id=12, amount=100))

    repository.get_by_id.return_value = shipment

    data = ShipmentUpdate(**valid_data.model_dump())
    data.order_id = 158

    with pytest.raises(ConflictException, match="Shipments containing items cannot be assigned to another order"):
        service.update(1, data)

    repository.update.assert_not_called()
    repository.commit.assert_not_called()

    # Hiermee testen we of de ordervalidatie niet omzeild kan worden via de algemene update.

def test_update_rollback(service, repository, valid_data):
    shipment = Shipment(id=1, **valid_data.model_dump())

    repository.get_by_id.return_value = shipment
    repository.get_by_reference.return_value = shipment
    repository.update.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    data = ShipmentUpdate(**valid_data.model_dump())

    with pytest.raises(ConflictException):
        service.update(1, data)

    repository.rollback.assert_called_once()
    repository.commit.assert_not_called()

def test_update_unexpected_error(service, repository, valid_data):
    shipment = Shipment(id=1, **valid_data.model_dump())

    repository.get_by_id.return_value = shipment
    repository.get_by_reference.return_value = shipment
    repository.update.side_effect = RuntimeError("Unexpected error")

    data = ShipmentUpdate(**valid_data.model_dump())

    with pytest.raises(RuntimeError, match="Unexpected error"):
        service.update(1, data)

    repository.rollback.assert_called_once()
    repository.commit.assert_not_called()


@pytest.mark.parametrize("status", [
    ShipmentStatus.SCHEDULED,
    ShipmentStatus.CANCELLED
])
def test_delete_shipment(service, repository, status):
    shipment = Shipment(id=1, shipment_status=status)

    repository.get_by_id.return_value = shipment

    service.delete(1)

    repository.delete.assert_called_once_with(shipment)
    repository.commit.assert_called_once()
    repository.rollback.assert_not_called()

def test_delete_nonexistent_shipment(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException, match="Shipment not found"):
        service.delete(999999)

    repository.delete.assert_not_called()
    repository.commit.assert_not_called()

def test_delete_delivered_shipment(service, repository):
    shipment = Shipment(id=1, shipment_status=ShipmentStatus.DELIVERED)

    repository.get_by_id.return_value = shipment

    with pytest.raises(ConflictException, match="Delivered shipments cannot be deleted"):
        service.delete(1)

    repository.delete.assert_not_called()
    repository.commit.assert_not_called()

def test_delete_transit_shipment(service, repository):
    shipment = Shipment(id=1, shipment_status=ShipmentStatus.TRANSIT)

    repository.get_by_id.return_value = shipment

    with pytest.raises(ConflictException, match="Shipments in transit cannot be deleted"):
        service.delete(1)

    repository.delete.assert_not_called()
    repository.commit.assert_not_called()


def test_delete_rollback(service, repository):
    shipment = Shipment(id=1, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.delete.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    with pytest.raises(ConflictException):
        service.delete(1)

    repository.rollback.assert_called_once()
    repository.commit.assert_not_called()

def test_delete_unexpected_error(service, repository):
    shipment = Shipment(id=1, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.delete.side_effect = RuntimeError("Unexpected error")

    with pytest.raises(RuntimeError, match="Unexpected error"):
        service.delete(1)

    repository.rollback.assert_called_once()
    repository.commit.assert_not_called()


def test_get_shipment_items(service, repository):
    shipment = Shipment(id=1)
    items = [
        ShipmentItem(item_id=12, amount=100),
        ShipmentItem(item_id=25, amount=50)
    ]

    repository.get_by_id.return_value = shipment
    repository.get_items.return_value = items

    result = service.get_items(1)

    assert result == items
    repository.get_items.assert_called_once_with(shipment)

def test_get_empty_shipment_items(service, repository):
    shipment = Shipment(id=1)

    repository.get_by_id.return_value = shipment
    repository.get_items.return_value = []

    result = service.get_items(1)

    assert result == []
    repository.get_items.assert_called_once_with(shipment)


def test_get_items_nonexistent_shipment(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.get_items(999999)

    repository.get_items.assert_not_called()


def test_update_shipment_items(service, repository):
    shipment = Shipment(id=1, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.update_items.return_value = shipment

    data = ShipmentItemsUpdate(items=[
        ShipmentItemCreate(item_id=12, amount=100),
        ShipmentItemCreate(item_id=25, amount=50)
    ])

    result = service.update_items(1, data)

    assert result == shipment
    repository.update_items.assert_called_once()
    repository.commit.assert_called_once()
    repository.rollback.assert_not_called()

    args = repository.update_items.call_args.args

    assert args[0] == shipment
    assert len(args[1]) == 2
    assert isinstance(args[1][0], ShipmentItem)
    assert args[1][0].item_id == 12
    assert args[1][0].amount == 100
    assert args[1][1].item_id == 25
    assert args[1][1].amount == 50

    # Met call_args halen we de argumenten op die aan de mock zijn meegegeven.
    # Hiermee controleren we of de schema objecten goed zijn omgezet naar ORM objecten.

def test_update_shipment_items_empty(service, repository):
    shipment = Shipment(id=1, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.update_items.return_value = shipment

    data = ShipmentItemsUpdate(items=[])

    result = service.update_items(1, data)

    assert result == shipment
    repository.update_items.assert_called_once_with(shipment, [])
    repository.commit.assert_called_once()

def test_update_items_nonexistent_shipment(service, repository):
    repository.get_by_id.return_value = None

    data = ShipmentItemsUpdate(items=[])

    with pytest.raises(NotFoundException):
        service.update_items(999999, data)

    repository.update_items.assert_not_called()
    repository.commit.assert_not_called()

@pytest.mark.parametrize("status", [
    ShipmentStatus.TRANSIT,
    ShipmentStatus.DELIVERED,
    ShipmentStatus.CANCELLED
])
def test_update_items_invalid_status(service, repository, status):
    shipment = Shipment(id=1, shipment_status=status)

    repository.get_by_id.return_value = shipment

    data = ShipmentItemsUpdate(items=[
        ShipmentItemCreate(item_id=12, amount=100)
    ])

    with pytest.raises(ConflictException, match="Only scheduled shipments can have their items updated"):
        service.update_items(1, data)

    repository.update_items.assert_not_called()
    repository.commit.assert_not_called()


def test_update_items_rollback(service, repository):
    shipment = Shipment(id=1, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.update_items.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    data = ShipmentItemsUpdate(items=[
        ShipmentItemCreate(item_id=12, amount=100)
    ])

    with pytest.raises(ConflictException):
        service.update_items(1, data)

    repository.rollback.assert_called_once()
    repository.commit.assert_not_called()

def test_update_items_unexpected_error(service, repository):
    shipment = Shipment(id=1, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.update_items.side_effect = RuntimeError("Unexpected error")

    data = ShipmentItemsUpdate(items=[
        ShipmentItemCreate(item_id=12, amount=100)
    ])

    with pytest.raises(RuntimeError, match="Unexpected error"):
        service.update_items(1, data)

    repository.rollback.assert_called_once()
    repository.commit.assert_not_called()

# shipmentorders
def test_get_shipment_order(service, repository):
    shipment = Shipment(id=1, order_id=157)

    repository.get_by_id.return_value = shipment
    repository.get_order.return_value = 157

    result = service.get_order(1)

    assert result == 157
    repository.get_order.assert_called_once_with(shipment)


def test_get_order_nonexistent_shipment(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.get_order(999999)

    repository.get_order.assert_not_called()


def test_update_shipment_order(service, repository):
    shipment = Shipment(id=1, order_id=157, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.update_order.return_value = Shipment(id=1, order_id=158, shipment_status=ShipmentStatus.SCHEDULED)

    data = ShipmentOrderUpdate(order_id=158)

    result = service.update_order(1, data)

    assert result.order_id == 158
    repository.update_order.assert_called_once_with(shipment, 158)
    repository.commit.assert_called_once()
    repository.rollback.assert_not_called()


def test_update_order_nonexistent_shipment(service, repository):
    repository.get_by_id.return_value = None

    data = ShipmentOrderUpdate(order_id=158)

    with pytest.raises(NotFoundException):
        service.update_order(999999, data)

    repository.update_order.assert_not_called()
    repository.commit.assert_not_called()


@pytest.mark.parametrize("status", [
    ShipmentStatus.TRANSIT,
    ShipmentStatus.DELIVERED,
    ShipmentStatus.CANCELLED
])
def test_update_order_invalid_status(service, repository, status):
    shipment = Shipment(id=1, order_id=157, shipment_status=status)

    repository.get_by_id.return_value = shipment

    data = ShipmentOrderUpdate(order_id=158)

    with pytest.raises(ConflictException, match="Only scheduled shipments can have their order updated"):
        service.update_order(1, data)

    repository.update_order.assert_not_called()
    repository.commit.assert_not_called()


def test_update_shipment_order_with_items(service, repository):
    shipment = Shipment(id=1, order_id=157, shipment_status=ShipmentStatus.SCHEDULED)
    shipment.items.append(ShipmentItem(item_id=12, amount=100))

    repository.get_by_id.return_value = shipment

    data = ShipmentOrderUpdate(order_id=158)

    with pytest.raises(ConflictException, match="Shipments containing items cannot be assigned to another order"):
        service.update_order(1, data)

    repository.update_order.assert_not_called()
    repository.commit.assert_not_called()

    # Een shipment met bestaande items mag voorlopig niet aan een andere order gekoppeld worden.


def test_update_same_shipment_order(service, repository):
    shipment = Shipment(id=1, order_id=157, shipment_status=ShipmentStatus.SCHEDULED)
    shipment.items.append(ShipmentItem(item_id=12, amount=100))

    repository.get_by_id.return_value = shipment
    repository.update_order.return_value = shipment

    data = ShipmentOrderUpdate(order_id=157)

    result = service.update_order(1, data)

    assert result.order_id == 157
    repository.update_order.assert_called_once_with(shipment, 157)
    repository.commit.assert_called_once()


def test_update_order_rollback(service, repository):
    shipment = Shipment(id=1, order_id=157, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.update_order.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    data = ShipmentOrderUpdate(order_id=158)

    with pytest.raises(ConflictException):
        service.update_order(1, data)

    repository.rollback.assert_called_once()
    repository.commit.assert_not_called()

def test_update_order_unexpected_error(service, repository):
    shipment = Shipment(id=1, order_id=157, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.update_order.side_effect = RuntimeError("Unexpected error")

    data = ShipmentOrderUpdate(order_id=158)

    with pytest.raises(RuntimeError, match="Unexpected error"):
        service.update_order(1, data)

    repository.rollback.assert_called_once()
    repository.commit.assert_not_called()



# status overgangen testen
@pytest.mark.parametrize("current_status, new_status", [
    (ShipmentStatus.SCHEDULED, ShipmentStatus.SCHEDULED),
    (ShipmentStatus.SCHEDULED, ShipmentStatus.TRANSIT),
    (ShipmentStatus.SCHEDULED, ShipmentStatus.CANCELLED),
    (ShipmentStatus.TRANSIT, ShipmentStatus.TRANSIT),
    (ShipmentStatus.TRANSIT, ShipmentStatus.DELIVERED)
])
def test_valid_status_transition(service, current_status, new_status):
    service._validate_status_transition(current_status, new_status)


@pytest.mark.parametrize("current_status, new_status", [
    (ShipmentStatus.SCHEDULED, ShipmentStatus.DELIVERED),
    (ShipmentStatus.TRANSIT, ShipmentStatus.SCHEDULED),
    (ShipmentStatus.TRANSIT, ShipmentStatus.CANCELLED),
    (ShipmentStatus.DELIVERED, ShipmentStatus.SCHEDULED),
    (ShipmentStatus.DELIVERED, ShipmentStatus.TRANSIT),
    (ShipmentStatus.DELIVERED, ShipmentStatus.DELIVERED),
    (ShipmentStatus.DELIVERED, ShipmentStatus.CANCELLED),
    (ShipmentStatus.CANCELLED, ShipmentStatus.SCHEDULED),
    (ShipmentStatus.CANCELLED, ShipmentStatus.TRANSIT),
    (ShipmentStatus.CANCELLED, ShipmentStatus.DELIVERED),
    (ShipmentStatus.CANCELLED, ShipmentStatus.CANCELLED)
])
def test_invalid_status_transition(service, current_status, new_status):
    with pytest.raises(ConflictException, match="Invalid shipment status transition"):
        service._validate_status_transition(current_status, new_status)

    # We testen alle combinaties die volgens onze statusvalidatie niet toegestaan zijn.


@pytest.mark.parametrize("status", [
    ShipmentStatus.SCHEDULED,
    ShipmentStatus.TRANSIT,
    ShipmentStatus.DELIVERED,
    ShipmentStatus.CANCELLED
])
def test_valid_past_shipment_date(service, status):
    shipment_date = datetime.now(timezone.utc) - timedelta(days=1)

    service._validate_shipment_date(shipment_date, status)


@pytest.mark.parametrize("status", [
    ShipmentStatus.SCHEDULED,
    ShipmentStatus.CANCELLED
])
def test_valid_future_shipment_date(service, status):
    shipment_date = datetime.now(timezone.utc) + timedelta(days=1)

    service._validate_shipment_date(shipment_date, status)



@pytest.mark.parametrize("status", [
    ShipmentStatus.TRANSIT,
    ShipmentStatus.DELIVERED
])
def test_invalid_future_shipment_date(service, status):
    shipment_date = datetime.now(timezone.utc) + timedelta(days=1)

    with pytest.raises(ConflictException, match="Shipment date cannot be in the future"):
        service._validate_shipment_date(shipment_date, status)

    # Met timedelta genereren we een datum die altijd in de toekomst ligt.


@pytest.mark.parametrize("status", [
    ShipmentStatus.SCHEDULED,
    ShipmentStatus.CANCELLED
])
def test_valid_missing_shipment_date(service, status):
    service._validate_shipment_date(None, status)


@pytest.mark.parametrize("status", [
    ShipmentStatus.TRANSIT,
    ShipmentStatus.DELIVERED
])
def test_invalid_missing_shipment_date(service, status):
    with pytest.raises(ConflictException, match="Shipment date is required for this status"):
        service._validate_shipment_date(None, status)


def test_update_invalid_shipment_date(service, repository, valid_data):
    shipment = Shipment(id=1, **valid_data.model_dump())

    repository.get_by_id.return_value = shipment

    data = ShipmentUpdate(**valid_data.model_dump())
    data.shipment_status = ShipmentStatus.TRANSIT
    data.shipment_date = datetime.now(timezone.utc) + timedelta(days=1)

    with pytest.raises(ConflictException, match="Shipment date cannot be in the future"):
        service.update(1, data)

    repository.update.assert_not_called()
    repository.commit.assert_not_called()

    # Hiermee controleren we of de datumvalidatie ook daadwerkelijk binnen update word uitgevoerd.


def test_update_commit_error(service, repository, valid_data):
    shipment = Shipment(id=1, **valid_data.model_dump())

    repository.get_by_id.return_value = shipment
    repository.get_by_reference.return_value = shipment
    repository.update.return_value = shipment
    repository.commit.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    data = ShipmentUpdate(**valid_data.model_dump())

    with pytest.raises(ConflictException):
        service.update(1, data)

    repository.update.assert_called_once_with(shipment)
    repository.commit.assert_called_once()
    repository.rollback.assert_called_once()


def test_delete_commit_error(service, repository):
    shipment = Shipment(id=1, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.commit.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    with pytest.raises(ConflictException):
        service.delete(1)

    repository.delete.assert_called_once_with(shipment)
    repository.commit.assert_called_once()
    repository.rollback.assert_called_once()

def test_update_items_commit_error(service, repository):
    shipment = Shipment(id=1, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.update_items.return_value = shipment
    repository.commit.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    data = ShipmentItemsUpdate(items=[
        ShipmentItemCreate(item_id=12, amount=100)
    ])

    with pytest.raises(ConflictException):
        service.update_items(1, data)

    repository.update_items.assert_called_once()
    repository.commit.assert_called_once()
    repository.rollback.assert_called_once()

def test_update_order_commit_error(service, repository):
    shipment = Shipment(id=1, order_id=157, shipment_status=ShipmentStatus.SCHEDULED)

    repository.get_by_id.return_value = shipment
    repository.update_order.return_value = shipment
    repository.commit.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    data = ShipmentOrderUpdate(order_id=158)

    with pytest.raises(ConflictException):
        service.update_order(1, data)

    repository.update_order.assert_called_once_with(shipment, 158)
    repository.commit.assert_called_once()
    repository.rollback.assert_called_once()

