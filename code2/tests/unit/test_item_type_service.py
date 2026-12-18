import pytest
from unittest.mock import Mock

from api.models.item_type import ItemType
from api.repositories.item_type import ItemTypeRepository
from api.services.item_type import ItemTypeService
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from api.schemas.item_type import ItemTypeCreate, ItemTypeUpdate
from sqlalchemy.exc import IntegrityError


@pytest.fixture
def valid_data():
    return ItemTypeCreate(
        name="Test Item_type",
        description="Single Test",
    )


@pytest.fixture
def repository():
    return Mock(spec=ItemTypeRepository)


@pytest.fixture
def service(repository):
    return ItemTypeService(repository)


def test_get_nonexistent_item_type(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.get_by_id(999999)


#

def test_get_existing_item_type(service, repository):
    item_type = ItemType(id=1, name="Test Item_type")

    repository.get_by_id.return_value = item_type

    result = service.get_by_id(1)

    assert result == item_type
    repository.get_by_id.assert_called_once_with(1)


def test_create_item_type(service, repository, valid_data):
    repository.create.side_effect = lambda item_type: item_type

    result = service.create(valid_data)
    assert result.name == "Test Item_type"
    assert result.description == "Single Test"

    repository.create.assert_called_once()


def test_update_item_type(service, repository, valid_data):
    item_type = ItemType(id=1, name="Old Name")

    repository.get_by_id.return_value = item_type
    repository.update.return_value = item_type

    data = ItemTypeUpdate(**valid_data.model_dump())
    data.name = "New Name"

    result = service.update(1, data)

    assert result.name == "New Name"
    assert result.id == 1

    repository.update.assert_called_once_with(item_type)


def test_update_nonexistent_item_type(service, repository, valid_data):
    repository.get_by_id.return_value = None

    data = ItemTypeUpdate(**valid_data.model_dump())
    with pytest.raises(NotFoundException):
        service.update(999999, data)

    repository.update.assert_not_called()


def test_delete_item_type(service, repository):
    item_type = ItemType(id=1, name="Test Item_type")

    repository.get_by_id.return_value = item_type

    service.delete(1)

    repository.delete.assert_called_once_with(item_type)


def test_delete_nonexistent_item_type(service, repository):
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
