from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from api.models.shipment import Shipment, ShipmentStatus
from api.models.shipment_items import ShipmentItem


class ShipmentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, status: ShipmentStatus | None = None) -> list[Shipment]:
        statement = select(Shipment).options(selectinload(Shipment.items))

        if status is not None:
            statement = statement.where(Shipment.shipment_status == status)

        return list(self.db.scalars(statement).all())
    
        # Met selectinload halen we de gekoppelde items in batches op.
        # Hierdoor hoeven we niet voor iedere shipment een aparte query uit te voeren.
        # nogsteeds de mogelijkheid om op status te filteren
    

    def get_by_id(self, shipment_id: int) -> Shipment | None:
        return self.db.get(Shipment, shipment_id)

    def get_by_reference(self, reference: str) -> Shipment | None:
        statement = select(Shipment).where(Shipment.reference == reference)
        return self.db.scalars(statement).first()

    def get_by_order_id(self, order_id: int) -> list[Shipment]:
        statement = select(Shipment).where(Shipment.order_id == order_id)
        return list(self.db.scalars(statement).all())

        # Een order kan meerdere shipments hebben drm gebruiken we all ipv first.
    
    
    def create(self, shipment: Shipment) -> Shipment:
        self.db.add(shipment)
        self.db.flush()
        self.db.refresh(shipment)
        return shipment

        # Met flush voeren we de insert uit zonder de transactie definitief op te slaan.
        # Hierdoor kunnen we later nog een rollback doen als er iets fout gaat.
    

    def update(self, shipment: Shipment) -> Shipment:
        self.db.flush()
        self.db.refresh(shipment)
        return shipment


    def delete(self, shipment: Shipment) -> None:
        self.db.delete(shipment)
        self.db.flush()



    def get_items(self, shipment: Shipment) -> list[ShipmentItem]:
        return shipment.items

    
    def update_items(self, shipment: Shipment, items: list[ShipmentItem]) -> Shipment:
        shipment.items.clear()
        self.db.flush()

        shipment.items.extend(items)
        self.db.flush()

        return shipment

        # We verwijderen eerst de oude items en voegen daarna de nieuwe lijst toe.
        # Dmv de ORM relatie worden de shipment ids automatisch gekoppeld.
        # De eerste flush zorgt dat de oude koppelingen weg zijn voordat we nieuwe toevoegen.
    

    #dit moeten later veranderd worden als orders geimplementeerd is

    def get_order(self, shipment: Shipment) -> int:
        return shipment.order_id

    def update_order(self, shipment: Shipment, order_id: int) -> Shipment:
        shipment.order_id = order_id
        return self.update(shipment)

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
    