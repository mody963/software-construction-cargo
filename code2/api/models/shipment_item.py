from sqlalchemy import ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from api.database.connection import Base


class ShipmentItem(Base):
    __tablename__ = "shipment_items"

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_shipment_items_amount_positive"),
        UniqueConstraint("shipment_id", "item_id", name="uq_shipment_items_shipment_item"),
    )
# met __table_args__ kan je extra constraints toevoegen hier moet de amount meer dan 0 zijn 
# en moet de shimpent_id en item_id uniek zijn

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    shipment_id: Mapped[int] = mapped_column(ForeignKey("shipments.id", ondelete="CASCADE"), nullable=False) #ondelte="CASCADE" dit betekent dat als de shipment die gelinkt is gedelete wordt ook het shipmentItem wordt verwijdert door postgresql
    item_id: Mapped[int] = mapped_column(nullable=False, index=True) # zelfde als order id wanneer item af is Foreignkey item.id gebruiken zoals ook bij shiments.id
    amount: Mapped[int] = mapped_column(nullable=False)