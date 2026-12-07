from api.models.warehouse import Warehouse
from api.repositories.warehouse import WarehouseRepository
from api.schemas.warehouse import WarehouseCreate, WarehouseUpdate
#ConflictException gebruiken we wanneer een warehouse code al in gebruik is. Deze wordt straks omgezet naar een HTTP 409 Conflict
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from sqlalchemy.exc import IntegrityError #exception van SQLAlchemy die ontstaat wanneer een databasebewerking een integriteitsregel schendt.
class WarehouseService:
    def __init__(self, repository: WarehouseRepository):
        self.repository = repository #Het verschil is dat we nu een repository meegeven in plaats van een databasesessie.
        # Hierdoor hoeft de service niet rechtstreeks met PostgreSQL te communiceren. 

    def get_all(self) -> list[Warehouse]:
        return self.repository.get_all()

    def get_by_id(self, warehouse_id: int) -> Warehouse:
        warehouse = self.repository.get_by_id(warehouse_id) #We vragen de repository om een warehouse uit PostgreSQL op te halen.

        if warehouse is None:
            raise NotFoundException("Warehouse not found")

        return warehouse
    
    def create(self, data: WarehouseCreate) -> Warehouse:
        existing_warehouse = self.repository.get_by_code(data.code)

        if existing_warehouse is not None:
            raise ConflictException("Warehouse code already exists")
        
        #Zet een Pydantic-object om naar een Python-dictionary. / ** (dictionary unpacking)
        #Haalt de key-value-paren uit de dictionary en geeft deze als benoemde argumenten mee aan de constructor. 
        warehouse = Warehouse(**data.model_dump())

        try:
            return self.repository.create(warehouse)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Warehouse could not be created due to a database conflict")
    
    def update(self, warehouse_id: int, data: WarehouseUpdate) -> Warehouse:
        warehouse = self.get_by_id(warehouse_id)

        existing_warehouse = self.repository.get_by_code(data.code)

        if existing_warehouse is not None and existing_warehouse.id != warehouse_id:
            raise ConflictException("Warehouse code already exists")
        #.items() gebruiken om door een dictionary te lopen.
        for field, value in data.model_dump().items():
            #setattr() gebruiken om properties dynamisch te wijzigen.
            setattr(warehouse, field, value)

        try:
            return self.repository.update(warehouse)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Warehouse could not be updated due to a database conflict")


    def delete(self, warehouse_id: int) -> None:
        warehouse = self.get_by_id(warehouse_id)

        try:
            self.repository.delete(warehouse)

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Warehouse could not be deleted due to a database conflict")