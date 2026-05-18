from enum import Enum
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


class BookStatus(str, Enum):
    available = "available"
    issued = "issued"


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=500)
    status: BookStatus
    year: int = Field(ge=1000, le=2026)


class Book(BookCreate):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
