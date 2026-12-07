from sqlalchemy import create_engine, URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from api.config.settings import settings


DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=settings.DB_USER,
    password=settings.DB_PASSWORD,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 5}
)

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase): # bestaande class van sqlalchemy hierdoor weet het dat het een tabel in postgresql moet vertegenwoordiggen. 
    pass


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()