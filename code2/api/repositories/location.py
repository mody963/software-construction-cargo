from sqlalchemy import select
from sqlalchemy.orm import Session

from api.models.location import Location


class LocationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[Location]:
        statement = select(Location)
        return list(self.db.scalars(statement).all())

    def get_by_id(self, location_id: int) -> Location | None:
        return self.db.get(Location, location_id)

    def get_by_code(self, code: str) -> Location | None:
        statement = select(Location).where(Location.code == code)
        return self.db.scalars(statement).first()

    def get_by_warehouse_id(self, warehouse_id: int) -> list[Location]:
        statement = select(Location).where(
            Location.warehouse_id == warehouse_id
        )
        return list(self.db.scalars(statement).all())

    def create(self, location: Location) -> Location:
        self.db.add(location)
        self.db.commit()
        self.db.refresh(location)
        return location

    def update(self, location: Location) -> Location:
        self.db.commit()
        self.db.refresh(location)
        return location

    def delete(self, location: Location) -> None:
        self.db.delete(location)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()