from sqlalchemy import String, DateTime, func  # Tekst opslaan in PostgreSQL
# Aangeven welk Python-type gekoppeld is aan een databasekolom
from sqlalchemy.orm import Mapped, mapped_column
# SQLAlchemy vertellen dat onze class een ORM-model is
from api.database.connection import Base
from datetime import datetime


class ItemType(Base):  # dit is een ORM-model.
    # dit model hoort bij de tabel item_types in PostgreSQL.
    __tablename__ = "item_types"
    # index=True is bij een primary key eigenlijk overbodig, maar ik behoud deze voorlopig omdat de uitgevoerde migratie deze index al bevat.
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)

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
