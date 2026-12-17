from sqlalchemy import select
from sqlalchemy.orm import Session

from api.models.item import Item


class ItemRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[Item]:
        statement = select(Item)
        return list(self.db.scalars(statement).all())

    def get_by_id(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def get_by_code(self, code: str) -> Item | None:
        statement = select(Item).where(Item.code == code)
        return self.db.scalars(statement).first()

    def get_by_item_line_id(self, item_line_id: int) -> list[Item]:
        statement = select(Item).where(
            Item.item_line_id == item_line_id
        )
        return list(self.db.scalars(statement).all())

    def get_by_item_group_id(self, item_group_id: int) -> list[Item]:
        statement = select(Item).where(
            Item.item_group_id == item_group_id
        )
        return list(self.db.scalars(statement).all())

    def get_by_item_type_id(self, item_type_id: int) -> list[Item]:
        statement = select(Item).where(
            Item.item_type_id == item_type_id
        )
        return list(self.db.scalars(statement).all())

    def get_by_supplier_id(self, supplier_id: int) -> list[Item]:
        statement = select(Item).where(
            Item.supplier_id == supplier_id
        )
        return list(self.db.scalars(statement).all())

    def create(self, item: Item) -> Item:
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update(self, item: Item) -> Item:
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item: Item) -> None:
        self.db.delete(item)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()