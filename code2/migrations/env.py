from alembic import context
from logging.config import fileConfig

from api.database.connection import Base, engine
from api.models.warehouse import Warehouse  # noqa: F401
from api.models.client import Client  # noqa: F401

from api.models.shipment import Shipment
from api.models.shipment_items import ShipmentItem

from api.models.order import Order
from api.models.order_item import OrderItem

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


target_metadata = Base.metadata


def run_migrations_offline():
    context.configure(
        url=engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"}
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()