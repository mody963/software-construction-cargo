import pytest
# Met een Mock kunnen we onze repository simuleren zonder daadwerkelijk PostgreSQL te gebruiken.
from unittest.mock import Mock

from api.models.supplier import Supplier
from api.repositories.supplier import SupplierRepository
from api.services.supplier import SupplierService
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from api.schemas.supplier import SupplierCreate, SupplierUpdate
from sqlalchemy.exc import IntegrityError


@pytest.fixture
def valid_data():
    return SupplierCreate(
        code="SP001",
        name="Test Supplier",
        address="Teststraat 10",
        city="Rotterdam",
        zip_code="3011 AA",
        province="Zuid-Holland",
        country="Netherlands",
        contact_name="Test Manager",
        phone_number="0612345678",
        reference="Test Company"
    )


@pytest.fixture
def repository():

    # zorgt  ervoor dat onze Mock alleen attributen en methodes ondersteunt die ook in onze echte repository bestaan.
    return Mock(spec=SupplierRepository)


@pytest.fixture
def service(repository):
    return SupplierService(repository)


def test_get_nonexistent_supplier(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.get_by_id(999999)


def test_get_existing_supplier(service, repository):
    supplier = Supplier(id=1, code="SP001")

    repository.get_by_id.return_value = supplier

    result = service.get_by_id(1)

    assert result == supplier
    repository.get_by_id.assert_called_once_with(1)


def test_create_supplier(service, repository, valid_data):
    repository.get_by_code.return_value = None
    # retourneert de gesimuleerde repository hetzelfde Supplier-object dat hij ontvangt.
    repository.create.side_effect = lambda supplier: supplier

    result = service.create(valid_data)

    assert result.code == "SP001"
    assert result.name == "Test Supplier"
    repository.create.assert_called_once()


def test_create_duplicate_code(service, repository, valid_data):
    repository.get_by_code.return_value = Supplier(
        id=1, code="SP001"
    )

    with pytest.raises(ConflictException):
        service.create(valid_data)

    # controleren we dat de service geen poging doet om het ongeldige supplier op te slaan.
    repository.create.assert_not_called()


def test_update_supplier(service, repository, valid_data):
    supplier = Supplier(id=1, code="SP001", name="Old Name")

    repository.get_by_id.return_value = supplier
    repository.get_by_code.return_value = supplier
    repository.update.return_value = supplier

    data = SupplierUpdate(**valid_data.model_dump())
    data.name = "New Name"

    result = service.update(1, data)

    assert result.name == "New Name"
    assert result.code == "SP001"

    repository.update.assert_called_once_with(supplier)


def test_update_duplicate_code(service, repository, valid_data):
    repository.get_by_id.return_value = Supplier(
        id=1, code="SP002"
    )

    repository.get_by_code.return_value = Supplier(
        id=2, code="SP001"
    )

    data = SupplierUpdate(**valid_data.model_dump())

    with pytest.raises(ConflictException):
        service.update(1, data)

    repository.update.assert_not_called()


def test_update_nonexistent_supplier(service, repository, valid_data):
    repository.get_by_id.return_value = None

    data = SupplierUpdate(**valid_data.model_dump())

    with pytest.raises(NotFoundException):
        service.update(999999, data)

    repository.update.assert_not_called()


def test_delete_supplier(service, repository):
    supplier = Supplier(id=1, code="SP001")

    repository.get_by_id.return_value = supplier

    service.delete(1)

    repository.delete.assert_called_once_with(supplier)


def test_delete_nonexistent_supplier(service, repository):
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
