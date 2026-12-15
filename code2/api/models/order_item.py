from sqlalchemy import ForeignKey, Numeric, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from api.database.connection import Base
from decimal import Decimal

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from api.models.order import Order


class OrderItem(Base):
    __tablename__ = "order_items"

    __table_args__ = (
        CheckConstraint(
            "item_id > 0",
            name="ck_order_items_item_id_positive"
        ),
        CheckConstraint(
            "amount > 0",
            name="ck_order_items_amount_positive"
        ),
        CheckConstraint(
            "unit_price >= 0",
            name="ck_order_items_unit_price_non_negative"
        ),
        UniqueConstraint(
            "order_id",
            "item_id",
            name="uq_order_items_order_id_item_id"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    item_id: Mapped[int] = mapped_column(nullable=False, index=True)

    amount: Mapped[int] = mapped_column(nullable=False)

    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="items"
    )