from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy.orm import mapped_column, Mapped

from src.db.base import Base
from src.orders.enum import OrderStatus
from src.orders.utils import gen_uuid


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_username: Mapped[str] = mapped_column(ForeignKey("users.username", nullable=False))
    uuid: Mapped[UUID] = mapped_column(nullable=False, default=gen_uuid())
    status: Mapped[OrderStatus] = mapped_column(default=OrderStatus.PENDING, nullable=False)
    products: Mapped[]