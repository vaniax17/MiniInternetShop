from typing import Dict
from uuid import UUID

from sqlalchemy import ForeignKey, String, JSON
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import mapped_column, Mapped

from src.db.base import Base


class ShoppingCart(Base):
    __tablename__ = "shopping_cart"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_username: Mapped[str] = mapped_column(ForeignKey("users.username"), nullable=False)
    product: Mapped[UUID] = mapped_column(ForeignKey("products.uuid"), nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    add_to_order: Mapped[bool] = mapped_column(default=True)