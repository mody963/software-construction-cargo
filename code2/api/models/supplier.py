from sqlalchemy import String, DateTime, func  # Tekst opslaan in PostgreSQL
# Aangeven welk Python-type gekoppeld is aan een databasekolom
from sqlalchemy.orm import Mapped, mapped_column
# SQLAlchemy vertellen dat onze class een ORM-model is
from api.database.connection import Base
from datetime import datetime


class Supplier(Base):  # dit is een ORM-model.
    # dit model hoort bij de tabel suppliers in PostgreSQL.
    __tablename__ = "suppliers"
    # index=True is bij een primary key eigenlijk overbodig, maar ik behoud deze voorlopig omdat de uitgevoerde migratie deze index al bevat.
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    # index =Maakt een index aan die zoekopdrachten kan versnellen
    code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    zip_code: Mapped[str] = mapped_column(String(30), nullable=False)
    province: Mapped[str] = mapped_column(String(100), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    contact_name: Mapped[str] = mapped_column(String(150), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(50), nullable=False)
    reference: Mapped[str] = mapped_column(String(150), nullable=False)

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
