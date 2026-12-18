from sqlalchemy import select
from sqlalchemy.orm import Session

from api.models.item_type import ItemType


class ItemTypeRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[ItemType]:
        statement = select(ItemType)
        return list(self.db.scalars(statement).all())

    def get_by_id(self, item_type_id: int) -> ItemType | None:
        return self.db.get(ItemType, item_type_id)

    def create(self, item_type: ItemType) -> ItemType:
        self.db.add(item_type)
        self.db.commit()
        self.db.refresh(item_type)
        return item_type

    def update(self, item_type: ItemType) -> ItemType:
        self.db.commit()
        self.db.refresh(item_type)
        return item_type

    def delete(self, item_type: ItemType) -> None:
        self.db.delete(item_type)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
