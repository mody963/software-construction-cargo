from sqlalchemy import select
from sqlalchemy.orm import Session
from api.models.item_groups import ItemGroup

class ItemGroupRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[ItemGroup]:
        statement = select(ItemGroup)
        return list(self.db.scalars(statement).all()) # scalar haallt de volledige items op uit resultatien (dus een group item obj hiero) 
    # [(ItemGroup1,), (ItemGroup2,), (ItemGroup3,)] dat wordt dus [ItemGroup1, ItemGroup2, ItemGroup3]
    # scalar is als je maar 1 item op wil halen en scalars is voor meerdere. 

    def get_by_id(self, item_group_id: int) -> ItemGroup | None:
        return self.db.get(ItemGroup, item_group_id)

    def create(self, item_group: ItemGroup) -> ItemGroup:
        self.db.add(item_group)
        self.db.commit()
        self.db.refresh(item_group)
        return item_group

    def update(self, item_group: ItemGroup) -> ItemGroup:
        self.db.commit()
        self.db.refresh(item_group)
        return item_group

    def delete(self, item_group: ItemGroup) -> None:
        self.db.delete(item_group)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()