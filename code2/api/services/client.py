from api.models.client import Client
from api.repositories.client import ClientRepository
from api.schemas.client import ClientCreate, ClientUpdate
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from sqlalchemy.exc import IntegrityError


class ClientService:
    def __init__(self, repository: ClientRepository):
        self.repository = repository

    def get_all(self) -> list[Client]:
        return self.repository.get_all()

    def get_by_id(self, client_id: int) -> Client:
        client = self.repository.get_by_id(client_id)

        if client is None:
            raise NotFoundException("Client not found")

        return client

    def create(self, data: ClientCreate) -> Client:
        client = Client(**data.model_dump())

        try:
            return self.repository.create(client)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Client could not be created due to a database conflict")

    def update(self, client_id: int, data: ClientUpdate) -> Client:
        client = self.get_by_id(client_id)

        for field, value in data.model_dump().items():
            setattr(client, field, value)

        try:
            return self.repository.update(client)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Client could not be updated due to a database conflict")

    def delete(self, client_id: int) -> None:
        client = self.get_by_id(client_id)

        try:
            self.repository.delete(client)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Client could not be deleted due to a database conflict")