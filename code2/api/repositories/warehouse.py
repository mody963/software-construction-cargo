from sqlalchemy import select #SQL SELECT-query opbouwen
from sqlalchemy.orm import Session #Databasebewerkingen uitvoeren binnen een sessie

from api.models.warehouse import Warehouse #Het ORM-model dat wij zelf hebben gemaakt

class WarehouseRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[Warehouse]:
        statement = select(Warehouse)
        return list(self.db.scalars(statement).all()) #voert de query uit en geeft Warehouse-objecten terug. all is voor alle resultaten en list zet ze in een list
    
    def get_by_id(self, warehouse_id: int) -> Warehouse | None:
        return self.db.get(Warehouse, warehouse_id)

    def get_by_code(self, code: str) -> Warehouse | None:
        statement = select(Warehouse).where(Warehouse.code == code)
        return self.db.scalars(statement).first()

    def create(self, warehouse: Warehouse) -> Warehouse:
        self.db.add(warehouse) #toevoegen niet opslaan
        self.db.commit() #  de transactie is definitief opgeslagen. eig een insert querry 
        self.db.refresh(warehouse) # haalt gegevens opnieuw op en waardes worden gegenereerd zoals: id createdat and updatedat
        return warehouse
    
    def update(self, warehouse: Warehouse) -> Warehouse:
        self.db.commit()
        self.db.refresh(warehouse)
        return warehouse

    def delete(self, warehouse: Warehouse) -> None:
        self.db.delete(warehouse) # gewoon delete
        self.db.commit() # voert het uit, hier gebruiken we geen refresh omdat de warehouse niet meer bestaat
    
    def rollback(self) -> None: ## voor cancellen
        self.db.rollback()