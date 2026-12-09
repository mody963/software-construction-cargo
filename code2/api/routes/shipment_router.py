from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.database.connection import get_db
from api.repositories.shipment import ShipmentRepository
from api.services.shipment import ShipmentService
from api.models.shipment import ShipmentStatus
from api.schemas.shipment import ShipmentResponse, ShipmentCreate, ShipmentUpdate, ShipmentItemResponse, ShipmentItemsUpdate, ShipmentOrderUpdate


router = APIRouter(
    prefix="/shipments",
    tags=["Shipments"]
)

    # dependencies injection
def get_shipment_service(
    db: Session = Depends(get_db)
) -> ShipmentService:

    repository = ShipmentRepository(db)
    return ShipmentService(repository)

    # FastAPI maakt via get_db een databasesessie beschikbaar.
    # Hiermee maken we de repository aan die we vervolgens meegeven aan de service.

#getall
@router.get("", response_model=list[ShipmentResponse])
def get_all(
    status: ShipmentStatus | None = None,
    service: ShipmentService = Depends(get_shipment_service)
):
    return service.get_all(status)

#get via id
@router.get("/{shipment_id}", response_model=ShipmentResponse)
def get_by_id(
    shipment_id: int,
    service: ShipmentService = Depends(get_shipment_service)
):
    return service.get_by_id(shipment_id)

@router.post("", response_model=ShipmentResponse, status_code=201)
def create(
    data: ShipmentCreate,
    service: ShipmentService = Depends(get_shipment_service)
):
    return service.create(data)

@router.put("/{shipment_id}", response_model=ShipmentResponse)
def update(
    shipment_id: int,
    data: ShipmentUpdate,
    service: ShipmentService = Depends(get_shipment_service)
):
    return service.update(shipment_id, data)

@router.delete("/{shipment_id}", status_code=204)
def delete(
    shipment_id: int,
    service: ShipmentService = Depends(get_shipment_service)
):
    service.delete(shipment_id)


@router.get("/{shipment_id}/items", response_model=list[ShipmentItemResponse])
def get_items(
    shipment_id: int,
    service: ShipmentService = Depends(get_shipment_service)
):
    return service.get_items(shipment_id)

@router.put("/{shipment_id}/items", response_model=ShipmentResponse)
def update_items(
    shipment_id: int,
    data: ShipmentItemsUpdate,
    service: ShipmentService = Depends(get_shipment_service)
):
    return service.update_items(shipment_id, data)


@router.get("/{shipment_id}/orders", response_model=int)
def get_order(
    shipment_id: int,
    service: ShipmentService = Depends(get_shipment_service)
):
    return service.get_order(shipment_id)

@router.put("/{shipment_id}/orders", response_model=ShipmentResponse)
def update_order(
    shipment_id: int,
    data: ShipmentOrderUpdate,
    service: ShipmentService = Depends(get_shipment_service)
):
    return service.update_order(shipment_id, data)