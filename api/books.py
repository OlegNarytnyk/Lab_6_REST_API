from typing import Optional, Literal
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from database.db import get_db
from schemas.book import Book, BookCreate, BookStatus
from services.book_service import (
    get_all_books_service,
    get_book_service,
    create_book_service,
    delete_book_service,
)
from auth.dependencies import get_current_user

router = APIRouter()


@router.get("/", response_model=list[Book], status_code=status.HTTP_200_OK)
async def read_books(
    status_filter: Optional[BookStatus] = Query(default=None, alias="status"),
    author: Optional[str] = None,
    sort_by: Optional[Literal["title", "year"]] = None,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await get_all_books_service(
        db=db,
        status=status_filter,
        author=author,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )


@router.get("/{book_id}", response_model=Book, status_code=status.HTTP_200_OK)
async def read_book(
    book_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await get_book_service(db, book_id)


@router.post("/", response_model=Book, status_code=status.HTTP_201_CREATED)
async def create_new_book(
    book: BookCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return await create_book_service(db, book)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_existing_book(
    book_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    await delete_book_service(db, book_id)
    return None
