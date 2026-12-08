# Endpoints groeperen en Dependency Injection binnen FastAPI
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

# Databasesessie aanmaken en afsluiten
from api.database.connection import get_db
from api.repositories.supplier import SupplierRepository  # Databasebewerkingen
from api.services.supplier import SupplierService  # Business logic
# Structuur van de API-response
from api.schemas.supplier import SupplierResponse, SupplierCreate, SupplierUpdate

router = APIRouter(
    prefix="/suppliers",
    tags=["Suppliers"]
)


def get_supplier_service(
    # FastAPI doet eerst get_db() om een databasesessie beschikbaar te maken.
    db: Session = Depends(get_db)
) -> SupplierService:

    repository = SupplierRepository(db)
    return SupplierService(repository)


@router.get("", response_model=list[SupplierResponse])
def get_all(
    service: SupplierService = Depends(get_supplier_service)
):
    return service.get_all()


@router.get("/{supplier_id}", response_model=SupplierResponse)
def get_by_id(
    supplier_id: int,
    service: SupplierService = Depends(get_supplier_service)
):
    return service.get_by_id(supplier_id)


@router.post("", response_model=SupplierResponse, status_code=201)
def create(
    data: SupplierCreate,
    service: SupplierService = Depends(get_supplier_service)
):
    return service.create(data)


@router.put("/{supplier_id}", response_model=SupplierResponse)
def update(
    supplier_id: int,
    data: SupplierUpdate,
    service: SupplierService = Depends(get_supplier_service)
):
    return service.update(supplier_id, data)


@router.delete("/{supplier_id}", status_code=204)
def delete(
    supplier_id: int,
    service: SupplierService = Depends(get_supplier_service)
):
    service.delete(supplier_id)
