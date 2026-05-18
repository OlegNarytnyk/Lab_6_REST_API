from uuid import UUID
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from repository.book_repository import (
    get_books,
    get_book_by_id,
    create_book,
    delete_book,
)


async def get_all_books_service(
    db: AsyncSession,
    status=None,
    author=None,
    sort_by=None,
    limit: int = 10,
    offset: int = 0,
):
    return await get_books(db, status, author, sort_by, limit, offset)


async def get_book_service(db: AsyncSession, book_id: UUID):
    book = await get_book_by_id(db, book_id)

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


async def create_book_service(db: AsyncSession, book_data):
    return await create_book(db, book_data.model_dump())


async def delete_book_service(db: AsyncSession, book_id: UUID):
    await delete_book(db, book_id)
