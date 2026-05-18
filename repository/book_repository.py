from uuid import UUID
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from models.book import BookModel


async def get_books(
    db: AsyncSession,
    status=None,
    author=None,
    sort_by=None,
    limit: int = 10,
    offset: int = 0,
):
    query = select(BookModel)

    if status:
        query = query.where(BookModel.status == status)

    if author:
        query = query.where(BookModel.author.ilike(author))

    if sort_by == "title":
        query = query.order_by(BookModel.title.asc())

    if sort_by == "year":
        query = query.order_by(BookModel.year.asc())

    query = query.limit(limit).offset(offset)

    result = await db.execute(query)
    return result.scalars().all()


async def get_book_by_id(db: AsyncSession, book_id: UUID):
    result = await db.execute(
        select(BookModel).where(BookModel.id == book_id)
    )
    return result.scalar_one_or_none()


async def create_book(db: AsyncSession, book_data: dict):
    book = BookModel(**book_data)
    db.add(book)
    await db.commit()
    await db.refresh(book)
    return book


async def delete_book(db: AsyncSession, book_id: UUID):
    await db.execute(
        delete(BookModel).where(BookModel.id == book_id)
    )
    await db.commit()
