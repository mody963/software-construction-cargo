from sqlalchemy import String, DateTime, func  #Tekst opslaan in PostgreSQL
from sqlalchemy.orm import Mapped, mapped_column #Aangeven welk Python-type gekoppeld is aan een databasekolom
from api.database.connection import Base #SQLAlchemy vertellen dat onze class een ORM-model is
from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy.orm import relationship

if TYPE_CHECKING:
    from api.models.location import Location


class Warehouse(Base): #dit is een ORM-model.
    __tablename__ = "warehouses" #dit model hoort bij de tabel warehouses in PostgreSQL.
    id: Mapped[int] = mapped_column(primary_key=True, index=True) #index=True is bij een primary key eigenlijk overbodig, maar ik behoud deze voorlopig omdat de uitgevoerde migratie deze index al bevat.
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True) #index =Maakt een index aan die zoekopdrachten kan versnellen
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    zip_code: Mapped[str] = mapped_column(String(30), nullable=False)
    province: Mapped[str] = mapped_column(String(100), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    contact_name: Mapped[str] = mapped_column(String(150), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(50), nullable=False)
    contact_email: Mapped[str] = mapped_column(String(150), nullable=False)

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
    locations: Mapped[list["Location"]] = relationship(
    back_populates="warehouse",
    passive_deletes="all" #PostgreSQL de verwijderbeperking afdwingen, in plaats van SQLAlchemy de foreign keys te laten leegmaken.
    #ook kan je straks warehouse.locations of locations.warehouse gebruiken
)
