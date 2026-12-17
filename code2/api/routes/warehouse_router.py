from fastapi import APIRouter, Depends #Endpoints groeperen en Dependency Injection binnen FastAPI
from sqlalchemy.orm import Session

from api.database.connection import get_db # Databasesessie aanmaken en afsluiten
from api.repositories.warehouse import WarehouseRepository # Databasebewerkingen
from api.services.warehouse import WarehouseService # Business logic
from api.schemas.warehouse import WarehouseResponse, WarehouseCreate, WarehouseUpdate # Structuur van de API-response

from api.schemas.location import LocationResponse
from api.services.location import LocationService
from api.routes.location_router import get_location_service

router = APIRouter(
    prefix="/warehouses",
    tags=["Warehouses"]
)

def get_warehouse_service(
    db: Session = Depends(get_db) # FastAPI doet eerst get_db() om een databasesessie beschikbaar te maken.
) -> WarehouseService:

    repository = WarehouseRepository(db)
    return WarehouseService(repository)

@router.get("", response_model=list[WarehouseResponse])
def get_all(
    service: WarehouseService = Depends(get_warehouse_service)
):
    return service.get_all()

@router.get("/{warehouse_id}", response_model=WarehouseResponse)
def get_by_id(
    warehouse_id: int,
    service: WarehouseService = Depends(get_warehouse_service)
):
    return service.get_by_id(warehouse_id)

@router.get(
    "/{warehouse_id}/locations",
    response_model=list[LocationResponse]
)
def get_locations(
    warehouse_id: int,
    service: LocationService = Depends(get_location_service)
):
    return service.get_by_warehouse_id(warehouse_id)

@router.post("", response_model=WarehouseResponse, status_code=201)
def create(
    data: WarehouseCreate,
    service: WarehouseService = Depends(get_warehouse_service)
):
    return service.create(data)

@router.put("/{warehouse_id}", response_model=WarehouseResponse)
def update(
    warehouse_id: int,
    data: WarehouseUpdate,
    service: WarehouseService = Depends(get_warehouse_service)
):
    return service.update(warehouse_id, data)

@router.delete("/{warehouse_id}", status_code=204)
def delete(
    warehouse_id: int,
    service: WarehouseService = Depends(get_warehouse_service)
):
    service.delete(warehouse_id)