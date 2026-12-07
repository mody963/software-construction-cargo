import pytest
from unittest.mock import Mock # Met een Mock kunnen we onze repository simuleren zonder daadwerkelijk PostgreSQL te gebruiken.

from api.models.warehouse import Warehouse
from api.repositories.warehouse import WarehouseRepository
from api.services.warehouse import WarehouseService
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from api.schemas.warehouse import WarehouseCreate, WarehouseUpdate
from sqlalchemy.exc import IntegrityError

@pytest.fixture
def valid_data():
    return WarehouseCreate(
        code="WH001",
        name="Test Warehouse",
        address="Teststraat 10",
        city="Rotterdam",
        zip_code="3011 AA",
        province="Zuid-Holland",
        country="Netherlands",
        contact_name="Test Manager",
        contact_phone="0612345678",
        contact_email="test@example.com"
    )

@pytest.fixture
def repository():
    
    return Mock(spec=WarehouseRepository) # zorgt  ervoor dat onze Mock alleen attributen en methodes ondersteunt die ook in onze echte repository bestaan.
@pytest.fixture
def service(repository):
    return WarehouseService(repository)

def test_get_nonexistent_warehouse(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.get_by_id(999999)

def test_get_existing_warehouse(service, repository):
    warehouse = Warehouse(id=1, code="WH001")

    repository.get_by_id.return_value = warehouse

    result = service.get_by_id(1)

    assert result == warehouse
    repository.get_by_id.assert_called_once_with(1)

def test_create_warehouse(service, repository, valid_data):
    repository.get_by_code.return_value = None
    repository.create.side_effect = lambda warehouse: warehouse #retourneert de gesimuleerde repository hetzelfde Warehouse-object dat hij ontvangt.

    result = service.create(valid_data)

    assert result.code == "WH001"
    assert result.name == "Test Warehouse"
    repository.create.assert_called_once()

def test_create_duplicate_code(service, repository, valid_data):
    repository.get_by_code.return_value = Warehouse(
        id=1, code="WH001"
    )

    with pytest.raises(ConflictException):
        service.create(valid_data)

    repository.create.assert_not_called() # controleren we dat de service geen poging doet om het ongeldige warehouse op te slaan.

def test_update_warehouse(service, repository, valid_data):
    warehouse = Warehouse(id=1, code="WH001", name="Old Name")

    repository.get_by_id.return_value = warehouse
    repository.get_by_code.return_value = warehouse
    repository.update.return_value = warehouse

    data = WarehouseUpdate(**valid_data.model_dump())
    data.name = "New Name"

    result = service.update(1, data)

    assert result.name == "New Name"
    assert result.code == "WH001"

    repository.update.assert_called_once_with(warehouse)


def test_update_duplicate_code(service, repository, valid_data):
    repository.get_by_id.return_value = Warehouse(
        id=1, code="WH002"
    )

    repository.get_by_code.return_value = Warehouse(
        id=2, code="WH001"
    )

    data = WarehouseUpdate(**valid_data.model_dump())

    with pytest.raises(ConflictException):
        service.update(1, data)

    repository.update.assert_not_called()

def test_update_nonexistent_warehouse(service, repository, valid_data):
    repository.get_by_id.return_value = None

    data = WarehouseUpdate(**valid_data.model_dump())

    with pytest.raises(NotFoundException):
        service.update(999999, data)

    repository.update.assert_not_called()

def test_delete_warehouse(service, repository):
    warehouse = Warehouse(id=1, code="WH001")

    repository.get_by_id.return_value = warehouse

    service.delete(1)

    repository.delete.assert_called_once_with(warehouse)

def test_delete_nonexistent_warehouse(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.delete(999999)

    repository.delete.assert_not_called()

def test_create_rollback(service, repository, valid_data):
    repository.get_by_code.return_value = None

    repository.create.side_effect = IntegrityError(
        None, None, Exception("Database conflict")
    )

    with pytest.raises(ConflictException):
        service.create(valid_data)

    repository.rollback.assert_called_once()