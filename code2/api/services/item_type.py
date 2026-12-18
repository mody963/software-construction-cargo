from api.models.item_type import ItemType
from api.repositories.item_type import ItemTypeRepository
from api.schemas.item_type import ItemTypeCreate, ItemTypeUpdate
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from sqlalchemy.exc import IntegrityError


class ItemTypeService:
    def __init__(self, repository: ItemTypeRepository):
        self.repository = repository

    def get_all(self) -> list[ItemType]:
        return self.repository.get_all()

    def get_by_id(self, item_type_id: int) -> ItemType:
        item_type = self.repository.get_by_id(item_type_id)

        if item_type is None:
            raise NotFoundException("Item_type not found")

        return item_type

    def create(self, data: ItemTypeCreate) -> ItemType:
        item_type = ItemType(**data.model_dump())

        try:
            return self.repository.create(item_type)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException(
                "Item_type could not be created due to a database conflict")

    def update(self, item_type_id: int, data: ItemTypeUpdate) -> ItemType:
        item_type = self.get_by_id(item_type_id)

        for field, value in data.model_dump().items():
            setattr(item_type, field, value)

        try:
            return self.repository.update(item_type)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException(
                "Item_type could not be updated due to a database conflict")

    def delete(self, item_type_id: int) -> None:
        item_type = self.get_by_id(item_type_id)

        try:
            self.repository.delete(item_type)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException(
                "Item_type could not be deleted due to a database conflict")
