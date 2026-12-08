from api.models.shipment import Shipment, ShipmentStatus
from api.repositories.shipment import ShipmentRepository
from api.schemas.shipment import ShipmentCreate, ShipmentUpdate, ShipmentItemsUpdate, ShipmentOrderUpdate
from api.models.shipment_items import ShipmentItem
from api.exceptions.custom_exceptions import NotFoundException, ConflictException
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone


class ShipmentService:
    def __init__(self, repository: ShipmentRepository):
        self.repository = repository

    
    def get_all(self, status: ShipmentStatus | None = None) -> list[Shipment]:
        return self.repository.get_all(status)

    
    def get_by_id(self, shipment_id: int) -> Shipment:
        shipment = self.repository.get_by_id(shipment_id)

        if shipment is None:
            raise NotFoundException("Shipment not found")

        return shipment


    def create(self, data: ShipmentCreate) -> Shipment:
        self._validate_shipment_date(data.shipment_date, data.shipment_status)
        existing_shipment = self.repository.get_by_reference(data.reference)

        if existing_shipment is not None:
            raise ConflictException("Shipment reference already exists")

        shipment = Shipment(**data.model_dump())

        try:
            shipment = self.repository.create(shipment)
            self.repository.commit()
            return shipment

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Shipment could not be created due to a database conflict")

        except Exception:
            self.repository.rollback()
            raise

        # We controleren eerst of de reference al bestaat zodat er geen dubbele shipments ontstaan.
        # Dmv model_dump zetten we het pydantic schema om naar een dictionary.
        # De commit doen we pas als alles goed is gegaan zodat we bij een fout nog kunnen rollbacken.

    

    def update(self, shipment_id: int, data: ShipmentUpdate) -> Shipment:
        shipment = self.get_by_id(shipment_id)

        if shipment.shipment_status == ShipmentStatus.DELIVERED:
            raise ConflictException("Delivered shipments cannot be updated")

        self._validate_status_transition(shipment.shipment_status, data.shipment_status)
        self._validate_shipment_date(data.shipment_date, data.shipment_status)
        self._validate_order_update(shipment, data.order_id)

        existing_shipment = self.repository.get_by_reference(data.reference)

        if existing_shipment is not None and existing_shipment.id != shipment_id:
            raise ConflictException("Shipment reference already exists")

        try:
            for field, value in data.model_dump().items():
                setattr(shipment, field, value)

            shipment = self.repository.update(shipment)
            self.repository.commit()
            return shipment

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Shipment could not be updated due to a database conflict")

        except Exception:
            self.repository.rollback()
            raise

        # We controleren eerst of de shipment aangepast mag worden en of de reference al bestaat.
        # Met setattr passen we de properties aan zonder iedere property los te hoeven aanpassen.
        # Als alles goed is gegaan slaan we de wijzigingen op met commit.
    

    def delete(self, shipment_id: int) -> None:
        shipment = self.get_by_id(shipment_id)

        if shipment.shipment_status == ShipmentStatus.DELIVERED:
            raise ConflictException("Delivered shipments cannot be deleted")

        if shipment.shipment_status == ShipmentStatus.TRANSIT:
            raise ConflictException("Shipments in transit cannot be deleted")

        try:
            self.repository.delete(shipment)
            self.repository.commit()

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Shipment could not be deleted due to a database conflict")

        except Exception:
            self.repository.rollback()
            raise

        # Een shipment die al geleverd is mag niet meer verwijderd worden.
        # De gekoppelde shipment items worden dmv cascade ook verwijderd.


#ShipmentItems

    def get_items(self, shipment_id: int) -> list[ShipmentItem]:
        shipment = self.get_by_id(shipment_id)
        return self.repository.get_items(shipment)

    
    
    def update_items(self, shipment_id: int, data: ShipmentItemsUpdate) -> Shipment:
        shipment = self.get_by_id(shipment_id)

        if shipment.shipment_status != ShipmentStatus.SCHEDULED:
            raise ConflictException("Only scheduled shipments can have their items updated")

        items = [
            ShipmentItem(**item.model_dump())
            for item in data.items
        ]

        try:
            shipment = self.repository.update_items(shipment, items)
            self.repository.commit()
            return shipment

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Shipment items could not be updated due to a database conflict")

        except Exception:
            self.repository.rollback()
            raise

        # We zetten alle items uit het schema om naar ORM objecten.
        # De repository vervangt de oude items met de nieuwe lijst.
        # We doen pas een commit als alle wijzigingen goed zijn gegaan.


# order in shipment
    def get_order(self, shipment_id: int) -> int:
        shipment = self.get_by_id(shipment_id)
        return self.repository.get_order(shipment)


    def update_order(self, shipment_id: int, data: ShipmentOrderUpdate) -> Shipment:
        shipment = self.get_by_id(shipment_id)

        if shipment.shipment_status != ShipmentStatus.SCHEDULED:
            raise ConflictException("Only scheduled shipments can have their order updated")

        self._validate_order_update(shipment, data.order_id)

        try:
            shipment = self.repository.update_order(shipment, data.order_id)
            self.repository.commit()
            return shipment

        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Shipment order could not be updated due to a database conflict")

        except Exception:
            self.repository.rollback()
            raise
        # We controleren of de shipment nog ingepland staat en geen items bevat.
        # Hiermee voorkomen we voorlopig dat bestaande items aan een verkeerde order worden gekoppeld.

        # wat nog onbreekt:
#Controleren of de nieuwe order daadwerkelijk bestaat.
#Controleren of de nieuwe order geannuleerd is.
#Controleren of ShipmentItems bij de nieuwe order horen.
#Succesvolle orderwijzigingen testen op een geïsoleerde database.




    # HELP METHODS

    def _validate_status_transition(self, current_status: ShipmentStatus, new_status: ShipmentStatus) -> None:
        allowed_transitions = {
            ShipmentStatus.SCHEDULED: [ShipmentStatus.SCHEDULED, ShipmentStatus.TRANSIT, ShipmentStatus.CANCELLED],
            ShipmentStatus.TRANSIT: [ShipmentStatus.TRANSIT, ShipmentStatus.DELIVERED],
            ShipmentStatus.DELIVERED: [],
            ShipmentStatus.CANCELLED: []
        }

        if new_status not in allowed_transitions[current_status]:
            raise ConflictException("Invalid shipment status transition")

        # Per status geven we aan naar welke statussen deze mag veranderen.
        # Als de nieuwe status niet in de lijst voorkomt word de wijziging geweigerd.


    def _validate_shipment_date(self, shipment_date: datetime | None, status: ShipmentStatus) -> None:
        if status in [ShipmentStatus.TRANSIT, ShipmentStatus.DELIVERED]:
            if shipment_date is None:
                raise ConflictException("Shipment date is required for this status")

            if shipment_date > datetime.now(timezone.utc):
                raise ConflictException("Shipment date cannot be in the future")

        # Bij shipments die onderweg of geleverd zijn moet er een datum aanwezig zijn.
        # Deze datum mag niet in de toekomst liggen omdat de shipment al vertrokken is.
    


    def _validate_order_update(self, shipment: Shipment, order_id: int) -> None:
        if shipment.order_id == order_id:
            return

        if shipment.shipment_status != ShipmentStatus.SCHEDULED:
            raise ConflictException("Only scheduled shipments can have their order updated")

        if shipment.items:
            raise ConflictException("Shipments containing items cannot be assigned to another order")

        # Als de order id hetzelfde blijft hoeven we niks te controleren.
        # Anders controleren we of de shipment nog ingepland staat en geen items bevat.