from enum import Enum
from sqlalchemy import Enum as SQLEnum
from sqlalchemy import String, Text, DateTime, func, CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from api.database.connection import Base
from datetime import datetime

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from api.models.order_item import OrderItem
    from api.models.client import Client
    from api.models.warehouse import Warehouse


class OrderStatus(str, Enum):
    PENDING = "Pending"
    SHIPPED = "Shipped"
    CANCELLED = "Cancelled"


class Order(Base):
    __tablename__ = "orders"

    __table_args__ = (
        CheckConstraint("client_id > 0", name="ck_orders_client_id_positive"),
        CheckConstraint("warehouse_id > 0", name="ck_orders_warehouse_id_positive"),
        CheckConstraint("ship_to_client_id > 0", name="ck_orders_ship_to_client_id_positive"),
        CheckConstraint("bill_to_client_id > 0", name="ck_orders_bill_to_client_id_positive"),
        CheckConstraint("length(trim(reference)) > 0", name="ck_orders_reference_not_empty"),
        CheckConstraint("length(trim(customer_po_number)) > 0", name="ck_orders_customer_po_number_not_empty"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False, index=True)

    order_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    request_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    reference: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)

    customer_po_number: Mapped[str] = mapped_column(String(100), nullable=False)

    order_status: Mapped[OrderStatus] = mapped_column(
        SQLEnum(
            OrderStatus,
            name="order_status_enum",
            values_callable=lambda enum: [e.value for e in enum]
        ),
        nullable=False,
        index=True,
        server_default=OrderStatus.PENDING.value
    )

    shipping_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=False, index=True)

    ship_to_client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)

    bill_to_client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)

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

    items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    client: Mapped["Client"] = relationship(
        "Client",
        foreign_keys=[client_id]
    )

    ship_to_client: Mapped["Client"] = relationship(
        "Client",
        foreign_keys=[ship_to_client_id]
    )

    bill_to_client: Mapped["Client"] = relationship(
        "Client",
        foreign_keys=[bill_to_client_id]
    )

    warehouse: Mapped["Warehouse"] = relationship("Warehouse")