from sqlalchemy import String, DateTime, func #Tekst opslaan in PostgreSQL
from sqlalchemy.orm import Mapped, mapped_column #Aangeven welk Python-type gekoppeld is aan een databasekolom
from api.database.connection import Base #SQLAlchemy vertellen dat onze class een ORM-model is
from datetime import datetime


class Client(Base): # hierin overerven van base class omdat deze declarative base heeft staan. 
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    # 12 veldjes hierbij ogen ze niet 0 zijn dus vandaar dart de nullable false
    name: Mapped[str] = mapped_column(String(150), nullable=False) # mapped_column maakt er daadwerkelijk een vcolom van en dan met max lengte 150 in dit geval. 
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    zip_code: Mapped[str] = mapped_column(String(30), nullable=False)
    province: Mapped[str] = mapped_column(String(100), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    contact_name: Mapped[str] = mapped_column(String(150), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(50), nullable=False)
    contact_email: Mapped[str] = mapped_column(String(150), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now(),nullable=False)