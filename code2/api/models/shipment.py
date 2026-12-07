from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from api.database.connection import Base
from datetime import datetime


class Shipment(Base):
    __tablename__ = "shipments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    reference: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    order_id: Mapped[int] = mapped_column(nullable=False, index=True) # wanneer orders klaar is Foreignkey(orders.id) toevoegen aan het gedeelte tussen de haakjes,
    shipment_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    shipment_type: Mapped[str] = mapped_column(String(50), nullable=False)# later misschien een enum toevoegen om shipment type altijd correct te maken.
    shipment_status: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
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