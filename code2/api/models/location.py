from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.database.connection import Base

if TYPE_CHECKING: #	Maakt typecontrole mogelijk zonder circular imports tijdens het uitvoeren van de applicatie.
    from api.models.warehouse import Warehouse


class Location(Base):
    __tablename__ = "locations"

    id: Mapped[int] = mapped_column(primary_key=True)

    warehouse_id: Mapped[int] = mapped_column(
        ForeignKey("warehouses.id", ondelete="RESTRICT"), #Verwijst naar de primary key van Warehouse.
        #PostgreSQL voorkomt het verwijderen van een Warehouse waaraan Locations gekoppeld zijn.
        nullable=False,
        index=True
    )

    code: Mapped[str] = mapped_column(
    String(50), nullable=False, index=True
    )

    name: Mapped[str] = mapped_column(String(150), nullable=False)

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

    warehouse: Mapped["Warehouse"] = relationship(
        back_populates="locations" #Verbindt beide kanten van de ORM-relatie.
    )