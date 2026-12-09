from enum import Enum
from sqlalchemy import Enum as SQLEnum
from sqlalchemy import String, DateTime, func, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from api.database.connection import Base
from datetime import datetime

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from code2.api.models.shipment_items import ShipmentItem

class ShipmentStatus(str, Enum):
    SCHEDULED = "Scheduled"
    TRANSIT = "Transit"
    DELIVERED = "Delivered"
    CANCELLED = "Cancelled"

class Shipment(Base):
    __tablename__ = "shipments"

    __table_args__ = (
    CheckConstraint("order_id > 0", name="ck_shipments_order_id_positive"),
    CheckConstraint("length(trim(reference)) > 0", name="ck_shipments_reference_not_empty"),
)

    # checked of de order_id groter is dan 0 en lenght van de refrence groter is dan 0

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    reference: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    order_id: Mapped[int] = mapped_column(nullable=False, index=True) # wanneer orders klaar is Foreignkey(orders.id) toevoegen aan het gedeelte tussen de haakjes,
    shipment_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    shipment_type: Mapped[str] = mapped_column(String(50), nullable=False)# later misschien een enum toevoegen om shipment type altijd correct te maken.
    shipment_status: Mapped[ShipmentStatus] = mapped_column(SQLEnum(ShipmentStatus, name="shipment_status_enum", values_callable=lambda enum: [e.value for e in enum]), nullable=False, index=True, server_default=ShipmentStatus.SCHEDULED.value)
    carrier_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    shipping_method: Mapped[str] = mapped_column(String(50), nullable=False)
    payment_type: Mapped[str] = mapped_column(String(50), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    items: Mapped[list["ShipmentItem"]] = relationship("ShipmentItem", back_populates="shipment", cascade="all, delete-orphan", passive_deletes=True)

    # gebruik gemaakt van de module relations van orm omdat orm dan de relatie herkent en met 
    # .items hiermee kan je via shimpent.items alle shimpentItems ophalen en andersom
    # met shipment_item.shipment kan je de shipment bij een shimpent_item ophalen.