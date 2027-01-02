from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.database.connection import get_db
from api.repositories.item_group import ItemGroupRepository
from api.services.item_group import ItemGroupService
from api.schemas.item_group import ItemGroupResponse, ItemGroupCreate, ItemGroupUpdate


router = APIRouter(prefix="/item_groups", tags=["Item Groups"])


def get_item_group_service(db: Session = Depends(get_db)) -> ItemGroupService:

    repository = ItemGroupRepository(db)
    return ItemGroupService(repository)


@router.get("", response_model=list[ItemGroupResponse])
def get_all(service: ItemGroupService = Depends(get_item_group_service)):
    return service.get_all()


@router.get("/{item_group_id}", response_model=ItemGroupResponse)
def get_by_id(item_group_id: int, service: ItemGroupService = Depends(get_item_group_service)):
    return service.get_by_id(item_group_id)


@router.post("", response_model=ItemGroupResponse, status_code=201)
def create(data: ItemGroupCreate, service: ItemGroupService = Depends(get_item_group_service)):
    return service.create(data)


@router.put("/{item_group_id}", response_model=ItemGroupResponse)
def update(item_group_id: int, data: ItemGroupUpdate, service: ItemGroupService = Depends(get_item_group_service)):
    return service.update(item_group_id, data)


@router.delete("/{item_group_id}", status_code=204)
def delete(item_group_id: int, service: ItemGroupService = Depends(get_item_group_service)):
    service.delete(item_group_id)