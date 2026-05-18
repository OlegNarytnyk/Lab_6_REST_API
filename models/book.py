import uuid
from sqlalchemy import String, Integer, Enum, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from database.db import Base
from schemas.book import BookStatus


class BookModel(Base):
    __tablename__ = "books"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    author: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[BookStatus] = mapped_column(Enum(BookStatus), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
