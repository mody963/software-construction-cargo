from sqlalchemy.exc import IntegrityError

from api.models.location import Location
from api.repositories.location import LocationRepository
from api.repositories.warehouse import WarehouseRepository
from api.schemas.location import LocationCreate, LocationUpdate
from api.exceptions.custom_exceptions import (
    NotFoundException,
    ConflictException
)


class LocationService:
    def __init__(
        self,
        repository: LocationRepository,
        warehouse_repository: WarehouseRepository
    ):
        self.repository = repository
        self.warehouse_repository = warehouse_repository

    def get_all(self) -> list[Location]:
        return self.repository.get_all()

    def get_by_id(self, location_id: int) -> Location:
        location = self.repository.get_by_id(location_id)

        if location is None:
            raise NotFoundException("Location not found")

        return location

    def validate_warehouse(self, warehouse_id: int) -> None:
        warehouse = self.warehouse_repository.get_by_id(warehouse_id)

        if warehouse is None:
            raise NotFoundException("Warehouse not found")

    def get_by_warehouse_id(self, warehouse_id: int) -> list[Location]:
        self.validate_warehouse(warehouse_id)
        return self.repository.get_by_warehouse_id(warehouse_id)

    def create(self, data: LocationCreate) -> Location:
        self.validate_warehouse(data.warehouse_id)

        if self.repository.get_by_code(data.code) is not None:
            raise ConflictException("Location code already exists")

        location = Location(**data.model_dump())

        try:
            return self.repository.create(location)
        except IntegrityError:
            self.repository.rollback()
            raise ConflictException(
                "Location could not be created due to a database conflict"
            )

    def update(self, location_id: int, data: LocationUpdate) -> Location:
        location = self.get_by_id(location_id)

        self.validate_warehouse(data.warehouse_id)

        if data.code != location.code:
            if self.repository.get_by_code(data.code) is not None:
                raise ConflictException("Location code already exists")

        for field, value in data.model_dump().items():
            setattr(location, field, value)

        try:
            return self.repository.update(location)
        except IntegrityError:
            self.repository.rollback()
            raise ConflictException(
                "Location could not be updated due to a database conflict"
            )

    def delete(self, location_id: int) -> None:
        location = self.get_by_id(location_id)

        try:
            self.repository.delete(location)
        except IntegrityError:
            self.repository.rollback()
            raise ConflictException(
                "Location could not be deleted due to a database conflict"
            )