from sqlalchemy import select
from sqlalchemy.orm import Session

from api.models.client import Client


class ClientRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[Client]:
        statement = select(Client)
        return list(self.db.scalars(statement).all())

    def get_by_id(self, client_id: int) -> Client | None:
        return self.db.get(Client, client_id)

    def create(self, client: Client) -> Client:
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client

    def update(self, client: Client) -> Client:
        self.db.commit()
        self.db.refresh(client)
        return client

    def delete(self, client: Client) -> None:
        self.db.delete(client)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()