import pytest
from unittest.mock import Mock
from sqlalchemy.exc import IntegrityError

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