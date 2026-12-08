from sqlalchemy import select  # SQL SELECT-query opbouwen
# Databasebewerkingen uitvoeren binnen een sessie
from sqlalchemy.orm import Session

# Het ORM-model dat wij zelf hebben gemaakt
from api.models.supplier import Supplier


class SupplierRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[Supplier]:
        statement = select(Supplier)
        # voert de query uit en geeft Supplier-objecten terug. all is voor alle resultaten en list zet ze in een list
        return list(self.db.scalars(statement).all())

    def get_by_id(self, supplier_id: int) -> Supplier | None:
        return self.db.get(Supplier, supplier_id)

    def get_by_code(self, code: str) -> Supplier | None:
        statement = select(Supplier).where(Supplier.code == code)
        return self.db.scalars(statement).first()

    def create(self, supplier: Supplier) -> Supplier:
        self.db.add(supplier)  # toevoegen niet opslaan
        self.db.commit()  # de transactie is definitief opgeslagen. eig een insert querry
        # haalt gegevens opnieuw op en waardes worden gegenereerd zoals: id createdat and updatedat
        self.db.refresh(supplier)
        return supplier

    def update(self, supplier: Supplier) -> Supplier:
        self.db.commit()
        self.db.refresh(supplier)
        return supplier

    def delete(self, supplier: Supplier) -> None:
        self.db.delete(supplier)  # gewoon delete
        # voert het uit, hier gebruiken we geen refresh omdat de supplier niet meer bestaat
        self.db.commit()

    def rollback(self) -> None:  # voor cancellen
        self.db.rollback()
