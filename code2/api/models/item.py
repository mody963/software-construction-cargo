# dit is zonder ORM en relationships, want itemlines etc is nog niet geimplimenteerd
from datetime import datetime

from sqlalchemy import String, DateTime, Float, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from api.database.connection import Base


class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True)

    code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )

    description: Mapped[str] = mapped_column(String(255), nullable=False)
    barcode: Mapped[str] = mapped_column(String(50), nullable=False)
    model_number: Mapped[str] = mapped_column(String(50), nullable=False)
    commodity_code: Mapped[int] = mapped_column(nullable=False)
    unit_weight: Mapped[float] = mapped_column(Float, nullable=False)

    item_line_id: Mapped[int] = mapped_column(
        ForeignKey("item_lines.id", ondelete="RESTRICT"), # blocks you from deleting a parent record if any child records still reference it
        nullable=False,
        index=True
    )

    item_group_id: Mapped[int] = mapped_column(
        ForeignKey("item_groups.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    item_type_id: Mapped[int] = mapped_column(
        ForeignKey("item_types.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    min_purchase_qty: Mapped[int] = mapped_column(nullable=False)
    case_size: Mapped[int] = mapped_column(nullable=False)
    packaging_type: Mapped[str] = mapped_column(String(50), nullable=False)
    order_multiple: Mapped[int] = mapped_column(nullable=False)

    supplier_id: Mapped[int] = mapped_column(
        ForeignKey("suppliers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    supplier_sku: Mapped[str] = mapped_column(String(100), nullable=False)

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