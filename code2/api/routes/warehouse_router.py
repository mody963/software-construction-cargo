from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.database.connection import get_db
from api.repositories.warehouse import WarehouseRepository
from api.services.warehouse import WarehouseService
from api.schemas.warehouse import WarehouseResponse