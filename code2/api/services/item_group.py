from api.models.item_groups import ItemGroup
from api.repositories.item_group import ItemGroupRepository
from api.schemas.item_group import ItemGroupCreate, ItemGroupUpdate
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from sqlalchemy.exc import IntegrityError


class ItemGroupService:
    def __init__(self, repository: ItemGroupRepository):
        self.repository = repository

    def get_all(self) -> list[ItemGroup]:
        return self.repository.get_all()

    def get_by_id(self, item_group_id: int) -> ItemGroup:
        item_group = self.repository.get_by_id(item_group_id)

        if item_group is None:
            raise NotFoundException("Item group not found")

        return item_group

    def create(self, data: ItemGroupCreate) -> ItemGroup:
        item_group = ItemGroup(**data.model_dump())

        try:
            return self.repository.create(item_group)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Item group could not be created due to a database conflict")

    def update(self, item_group_id: int, data: ItemGroupUpdate) -> ItemGroup:
        item_group = self.get_by_id(item_group_id)

        for field, value in data.model_dump().items():
            setattr(item_group, field, value)

        try:
            return self.repository.update(item_group)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Item group could not be updated due to a database conflict")

    def delete(self, item_group_id: int) -> None:
        item_group = self.get_by_id(item_group_id)

        try:
            self.repository.delete(item_group)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Item group could not be deleted due to a database conflict")