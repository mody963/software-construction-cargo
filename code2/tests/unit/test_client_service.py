import pytest
from unittest.mock import Mock

from api.models.client import Client
from api.repositories.client import ClientRepository
from api.services.client import ClientService
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from api.schemas.client import ClientCreate, ClientUpdate
from sqlalchemy.exc import IntegrityError


@pytest.fixture
def valid_data():
    return ClientCreate(
        name="Test Client",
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
    return Mock(spec=ClientRepository)


@pytest.fixture
def service(repository):
    return ClientService(repository)


def test_get_nonexistent_client(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.get_by_id(999999)


# 

def test_get_existing_client(service, repository):
    client = Client(id=1, name="Test Client")

    repository.get_by_id.return_value = client

    result = service.get_by_id(1)

    assert result == client
    repository.get_by_id.assert_called_once_with(1)


def test_create_client(service, repository, valid_data):
    repository.create.side_effect = lambda client: client

    result = service.create(valid_data)   
    assert result.name == "Test Client"
    assert result.city == "Rotterdam"

    repository.create.assert_called_once()


def test_update_client(service, repository, valid_data):
    client = Client(id=1, name="Old Name")

    repository.get_by_id.return_value = client 
    repository.update.return_value = client

    data = ClientUpdate(**valid_data.model_dump())  
    data.name = "New Name"

    result = service.update(1, data)

    assert result.name == "New Name"
    assert result.id == 1

    repository.update.assert_called_once_with(client) 


def test_update_nonexistent_client(service, repository, valid_data):
    repository.get_by_id.return_value = None

    data = ClientUpdate(**valid_data.model_dump())
    with pytest.raises(NotFoundException):
        service.update(999999, data)

    repository.update.assert_not_called()


def test_delete_client(service, repository):
    client = Client(id=1, name="Test Client")

    repository.get_by_id.return_value = client

    service.delete(1) 

    repository.delete.assert_called_once_with(client)


def test_delete_nonexistent_client(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException): 
        service.delete(999999)

    repository.delete.assert_not_called()


def test_create_rollback(service, repository, valid_data):
    repository.create.side_effect = IntegrityError(
        None, None, Exception("Database conflict")
    )

    with pytest.raises(ConflictException):
        service.create(valid_data)

    repository.rollback.assert_called_once()