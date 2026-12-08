from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.database.connection import get_db
from api.repositories.client import ClientRepository
from api.services.client import ClientService
from api.schemas.client import ClientResponse, ClientCreate, ClientUpdate


router = APIRouter(prefix="/clients",tags=["Clients"])


def get_client_service(db: Session = Depends(get_db)) -> ClientService:

    repository = ClientRepository(db)
    return ClientService(repository)


@router.get("", response_model=list[ClientResponse])
def get_all( service: ClientService = Depends(get_client_service)):
    return service.get_all()


@router.get("/{client_id}", response_model=ClientResponse)
def get_by_id( client_id: int, service: ClientService = Depends(get_client_service)):
    return service.get_by_id(client_id)


@router.post("", response_model=ClientResponse, status_code=201)
def create(data: ClientCreate, service: ClientService = Depends(get_client_service)):
    return service.create(data)


@router.put("/{client_id}", response_model=ClientResponse)
def update(client_id: int, data: ClientUpdate, service: ClientService = Depends(get_client_service)):
    return service.update(client_id, data)


@router.delete("/{client_id}", status_code=204)
def delete(client_id: int, service: ClientService = Depends(get_client_service)):
    service.delete(client_id)