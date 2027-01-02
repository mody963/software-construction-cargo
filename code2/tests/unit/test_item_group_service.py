import pytest
from unittest.mock import Mock
from api.models.item_groups import ItemGroup
from api.repositories.item_group import ItemGroupRepository
from api.services.item_group import ItemGroupService
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from api.schemas.item_group import ItemGroupCreate, ItemGroupUpdate
from sqlalchemy.exc import IntegrityError


@pytest.fixture
def valid_data():
    return ItemGroupCreate(
        name="Vers",
        description="Temperature/handling regime: Vers"
    )


@pytest.fixture
def repository():
    return Mock(spec=ItemGroupRepository)


@pytest.fixture
def service(repository):
    return ItemGroupService(repository)


def test_get_all_item_groups(service, repository):
    item_groups = [ItemGroup(id=1, name="Vers"), ItemGroup(id=2, name="Diepvries")]
    repository.get_all.return_value = item_groups
    result = service.get_all()
    assert result == item_groups
    assert len(result) == 2
    repository.get_all.assert_called_once()


def test_get_all_item_groups_empty(service, repository):
    repository.get_all.return_value = []

    result = service.get_all()


    assert result == []
    repository.get_all.assert_called_once()


def test_get_nonexistent_item_group(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.get_by_id(999999)


def test_get_existing_item_group(service, repository):
    item_group = ItemGroup(id=1, name="Vers")

    repository.get_by_id.return_value = item_group

    result = service.get_by_id(1)   

    assert result == item_group
    repository.get_by_id.assert_called_once_with(1) 


def test_create_item_group(service, repository, valid_data):
    repository.create.side_effect = lambda item_group: item_group

    result = service.create(valid_data)

    assert result.name == "Vers" 
    assert result.description == "Temperature/handling regime: Vers"

    repository.create.assert_called_once()


def test_update_item_group(service, repository, valid_data): 
    item_group = ItemGroup(id=1, name="Old Name")

    repository.get_by_id.return_value = item_group
    repository.update.return_value = item_group

    data = ItemGroupUpdate(**valid_data.model_dump())
    data.name = "New Name"

    result = service.update(1, data)

    assert result.name == "New Name"
    assert result.description == valid_data.description 
    assert result.id == 1

    repository.update.assert_called_once_with(item_group)


def test_update_nonexistent_item_group(service, repository, valid_data): 
    repository.get_by_id.return_value = None

    data = ItemGroupUpdate(**valid_data.model_dump())

    with pytest.raises(NotFoundException):
        service.update(999999, data)

    repository.update.assert_not_called() 


def test_delete_item_group(service, repository):
    item_group = ItemGroup(id=1, name="Vers")
    repository.get_by_id.return_value = item_group
    service.delete(1)

    repository.delete.assert_called_once_with(item_group)


def test_delete_nonexistent_item_group(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        service.delete(999999)

    repository.delete.assert_not_called()


def test_create_rollback(service, repository, valid_data):
    repository.create.side_effect = IntegrityError(None, None, Exception("Database conflict"))

    with pytest.raises(ConflictException):
        service.create(valid_data)

    repository.rollback.assert_called_once()


def test_update_rollback(service, repository, valid_data):
    item_group = ItemGroup(id=1, name="Vers")

    repository.get_by_id.return_value = item_group
    repository.update.side_effect = IntegrityError(
        None, None, Exception("Database conflict")
    )

    data = ItemGroupUpdate(**valid_data.model_dump())

    with pytest.raises(ConflictException):
        service.update(1, data)

    repository.rollback.assert_called_once()


def test_delete_rollback(service, repository):
    item_group = ItemGroup(id=1, name="Vers")

    repository.get_by_id.return_value = item_group
    repository.delete.side_effect = IntegrityError(
        None, None, Exception("Database conflict")
    )

    with pytest.raises(ConflictException):
        service.delete(1)

    repository.rollback.assert_called_once()