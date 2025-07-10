from uuid import UUID

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import mapped_column, Mapped

from src.db.base import Base


class ShoppingCart(Base):
    __tablename__ = "shopping_cart"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_username: Mapped[str] = mapped_column(ForeignKey("users.username"), nullable=False)
    products: Mapped[list[UUID]] = mapped_column(ARRAY(String), nullable=False)
