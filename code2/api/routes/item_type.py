from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.database.connection import get_db
from api.repositories.item_type import ItemTypeRepository
from api.services.item_type import ItemTypeService
from api.schemas.item_type import ItemTypeResponse, ItemTypeCreate, ItemTypeUpdate


router = APIRouter(prefix="/item_types", tags=["ItemTypes"])


def get_item_type_service(db: Session = Depends(get_db)) -> ItemTypeService:

    repository = ItemTypeRepository(db)
    return ItemTypeService(repository)


@router.get("", response_model=list[ItemTypeResponse])
def get_all(service: ItemTypeService = Depends(get_item_type_service)):
    return service.get_all()


@router.get("/{item_type_id}", response_model=ItemTypeResponse)
def get_by_id(item_type_id: int, service: ItemTypeService = Depends(get_item_type_service)):
    return service.get_by_id(item_type_id)


@router.post("", response_model=ItemTypeResponse, status_code=201)
def create(data: ItemTypeCreate, service: ItemTypeService = Depends(get_item_type_service)):
    return service.create(data)


@router.put("/{item_type_id}", response_model=ItemTypeResponse)
def update(item_type_id: int, data: ItemTypeUpdate, service: ItemTypeService = Depends(get_item_type_service)):
    return service.update(item_type_id, data)


@router.delete("/{item_type_id}", status_code=204)
def delete(item_type_id: int, service: ItemTypeService = Depends(get_item_type_service)):
    service.delete(item_type_id)
