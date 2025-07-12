from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base
from src.core.utils import gen_uuid
from src.products.enum import ProductsCategories


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(nullable=False)
    category: Mapped[ProductsCategories] = mapped_column(nullable=False, default=ProductsCategories.OTHER)
    quantity: Mapped[int] = mapped_column(nullable=False, default=0)
    price: Mapped[float] = mapped_column(nullable=False)
    owner: Mapped[str] = mapped_column(ForeignKey("users.username"), nullable=False)
    uuid: Mapped[UUID] = mapped_column(nullable=False, default=gen_uuid(), unique=True)