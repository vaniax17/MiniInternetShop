from uuid import UUID

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base
from src.user.enum import UserRoles


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    role: Mapped[UserRoles] = mapped_column(default=UserRoles.USER)
    orders_uuids: Mapped[list[UUID]] = mapped_column(ARRAY(String), default=[])
    products_uuids: Mapped[UUID] = mapped_column(ARRAY(String), nullable=True)
