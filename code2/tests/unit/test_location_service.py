import pytest
from unittest.mock import Mock

from api.models.location import Location
from api.models.warehouse import Warehouse
from api.schemas.location import LocationCreate, LocationUpdate
from api.services.location import LocationService
from api.repositories.location import LocationRepository
from api.repositories.warehouse import WarehouseRepository
from api.exceptions.custom_exceptions import (
    NotFoundException,
    ConflictException
)


@pytest.fixture
def service():
    repository = Mock(spec=LocationRepository)
    warehouse_repository = Mock(spec=WarehouseRepository)

    warehouse_repository.get_by_id.return_value = Warehouse(id=1)
    repository.get_by_code.return_value = None

    return LocationService(repository, warehouse_repository)


@pytest.fixture
def location_data():
    return LocationCreate(
        warehouse_id=1,
        code="LOC-001",
        name="Test Location"
    )


def test_create_location(service, location_data):
    service.create(location_data)

    service.repository.create.assert_called_once()


def test_create_location_invalid_warehouse(service, location_data):
    service.warehouse_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.create(location_data)

    service.repository.create.assert_not_called()


def test_create_duplicate_location(service, location_data):
    service.repository.get_by_code.return_value = Location(id=1)

    with pytest.raises(ConflictException):
        service.create(location_data)

    service.repository.create.assert_not_called()


def test_get_nonexistent_location(service):
    service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.get_by_id(999999)


def test_update_duplicate_code(service):
    service.repository.get_by_id.return_value = Location(
        id=1,
        code="LOC-001"
    )

    service.repository.get_by_code.return_value = Location(
        id=2,
        code="LOC-002"
    )

    data = LocationUpdate(
        warehouse_id=1,
        code="LOC-002",
        name="Updated Location"
    )

    with pytest.raises(ConflictException):
        service.update(1, data)


def test_get_locations_by_warehouse(service):
    service.repository.get_by_warehouse_id.return_value = []

    assert service.get_by_warehouse_id(1) == []

    service.repository.get_by_warehouse_id.assert_called_once_with(1)