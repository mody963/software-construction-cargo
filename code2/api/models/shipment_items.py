from sqlalchemy import ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from api.database.connection import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from api.models.shipment import Shipment


class ShipmentItem(Base):
    __tablename__ = "shipment_items"

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_shipment_items_amount_positive"),
        UniqueConstraint("shipment_id", "item_id", name="uq_shipment_items_shipment_item"),
    )
# met __table_args__ kan je extra constraints toevoegen hier moet de amount meer dan 0 zijn 
# en er mogen geen dubbele ShipmentItems in staan door shipmentid en itemid als combinatie uniek temaken

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    shipment_id: Mapped[int] = mapped_column(ForeignKey("shipments.id", ondelete="CASCADE"), nullable=False) #ondelte="CASCADE" dit betekent dat als de shipment die gelinkt is gedelete wordt ook het shipmentItem wordt verwijdert door postgresql
    item_id: Mapped[int] = mapped_column(nullable=False, index=True) # zelfde als order id wanneer item af is Foreignkey item.id gebruiken zoals ook bij shiments.id
    amount: Mapped[int] = mapped_column(nullable=False)

    shipment: Mapped["Shipment"] = relationship("Shipment", back_populates="items")


    # gebruik gemaakt van de module relations van orm omdat orm dan de relatie herkent en met 
    # .items hiermee kan je via shimpent.items alle shimpentItems ophalen en andersom
    # met shipment_item.shipment kan je de shipment bij een shimpent_item ophalen.