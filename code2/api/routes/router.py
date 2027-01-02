from fastapi import APIRouter

from api.routes.health_router import router as health_router
from api.routes.warehouse_router import router as warehouse_router
from api.routes.client_router import router as client_router
from api.routes.shipment_router import router as shipment_router
from api.routes.location_router import router as location_router
from api.routes.item_group_router import router as item_group_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(warehouse_router)
api_router.include_router(client_router)
api_router.include_router(shipment_router)
api_router.include_router(location_router)
api_router.include_router(item_group_router)