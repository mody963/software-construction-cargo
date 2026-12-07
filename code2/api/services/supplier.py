from api.models.supplier import Supplier
from api.repositories.supplier import SupplierRepository
from api.schemas.supplier import SupplierCreate, SupplierUpdate
# ConflictException gebruiken we wanneer een supplier code al in gebruik is. Deze wordt straks omgezet naar een HTTP 409 Conflict
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
# exception van SQLAlchemy die ontstaat wanneer een databasebewerking een integriteitsregel schendt.
from sqlalchemy.exc import IntegrityError


class SupplierService:
    def __init__(self, repository: SupplierRepository):
        # Het verschil is dat we nu een repository meegeven in plaats van een databasesessie.
        self.repository = repository
        # Hierdoor hoeft de service niet rechtstreeks met PostgreSQL te communiceren.

    def get_all(self) -> list[Supplier]:
        return self.repository.get_all()

    def get_by_id(self, supplier_id: int) -> Supplier:
        # We vragen de repository om een supplier uit PostgreSQL op te halen.
        supplier = self.repository.get_by_id(supplier_id)

        if supplier is None:
            raise NotFoundException("Supplier not found")

        return supplier

    def create(self, data: SupplierCreate) -> Supplier:
        existing_supplier = self.repository.get_by_code(data.code)

        if existing_supplier is not None:
            raise ConflictException("Supplier code already exists")

        # Zet een Pydantic-object om naar een Python-dictionary. / ** (dictionary unpacking)
        # Haalt de key-value-paren uit de dictionary en geeft deze als benoemde argumenten mee aan de constructor.
        supplier = Supplier(**data.model_dump())

        try:
            return self.repository.create(supplier)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException(
                "Supplier could not be created due to a database conflict")

    def update(self, supplier_id: int, data: SupplierUpdate) -> Supplier:
        supplier = self.get_by_id(supplier_id)

        existing_supplier = self.repository.get_by_code(data.code)

        if existing_supplier is not None and existing_supplier.id != supplier_id:
            raise ConflictException("Supplier code already exists")
        # .items() gebruiken om door een dictionary te lopen.
        for field, value in data.model_dump().items():
            # setattr() gebruiken om properties dynamisch te wijzigen.
            setattr(supplier, field, value)

        try:
            return self.repository.update(supplier)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException(
                "Supplier could not be updated due to a database conflict")

    def delete(self, supplier_id: int) -> None:
        supplier = self.get_by_id(supplier_id)

        try:
            self.repository.delete(supplier)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException(
                "Supplier could not be deleted due to a database conflict")
