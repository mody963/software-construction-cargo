from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.database.connection import get_db
from api.repositories.location import LocationRepository
from api.repositories.warehouse import WarehouseRepository
from api.services.location import LocationService
from api.schemas.location import (
    LocationCreate,
    LocationUpdate,
    LocationResponse
)


router = APIRouter(
    prefix="/locations",
    tags=["Locations"]
)


def get_location_service(
    db: Session = Depends(get_db)
) -> LocationService:

    repository = LocationRepository(db)
    warehouse_repository = WarehouseRepository(db)

    return LocationService(repository, warehouse_repository)


@router.get("", response_model=list[LocationResponse])
def get_all(
    service: LocationService = Depends(get_location_service)
):
    return service.get_all()


@router.get("/{location_id}", response_model=LocationResponse)
def get_by_id(
    location_id: int,
    service: LocationService = Depends(get_location_service)
):
    return service.get_by_id(location_id)


@router.post("", response_model=LocationResponse, status_code=201)
def create(
    data: LocationCreate,
    service: LocationService = Depends(get_location_service)
):
    return service.create(data)


@router.put("/{location_id}", response_model=LocationResponse)
def update(
    location_id: int,
    data: LocationUpdate,
    service: LocationService = Depends(get_location_service)
):
    return service.update(location_id, data)


@router.delete("/{location_id}", status_code=204)
def delete(
    location_id: int,
    service: LocationService = Depends(get_location_service)
):
    service.delete(location_id)