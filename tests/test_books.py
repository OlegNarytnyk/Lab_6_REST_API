import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from main import app
from database.db import Base, get_db


TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DATABASE_URL)

TestingSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


async def get_auth_headers(client):
    response = await client.post("/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_login_returns_access_and_refresh_tokens():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_refresh_token_returns_new_tokens():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login_response = await client.post("/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })

        refresh_token = login_response.json()["refresh_token"]

        response = await client.post("/auth/refresh", json={
            "refresh_token": refresh_token
        })

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()


@pytest.mark.asyncio
async def test_books_endpoint_requires_token():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/books/")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_book_with_token():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        headers = await get_auth_headers(client)

        response = await client.post("/books/", json={
            "title": "Clean Code",
            "author": "Robert Martin",
            "description": "Book about clean code",
            "status": "available",
            "year": 2008
        }, headers=headers)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Clean Code"
    assert "id" in data


@pytest.mark.asyncio
async def test_get_all_books_with_pagination():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        headers = await get_auth_headers(client)

        for i in range(5):
            await client.post("/books/", json={
                "title": f"Book {i}",
                "author": "Author",
                "description": "Description",
                "status": "available",
                "year": 2020 + i
            }, headers=headers)

        response = await client.get("/books/?limit=2&offset=1", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_get_book_by_id():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        headers = await get_auth_headers(client)

        created = await client.post("/books/", json={
            "title": "Book One",
            "author": "Author One",
            "description": "Description",
            "status": "available",
            "year": 2021
        }, headers=headers)

        book_id = created.json()["id"]
        response = await client.get(f"/books/{book_id}", headers=headers)

    assert response.status_code == 200
    assert response.json()["id"] == book_id


@pytest.mark.asyncio
async def test_get_book_by_wrong_id_returns_404():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        headers = await get_auth_headers(client)

        response = await client.get(
            "/books/11111111-1111-1111-1111-111111111111",
            headers=headers,
        )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_book_is_idempotent():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        headers = await get_auth_headers(client)

        book_id = "11111111-1111-1111-1111-111111111111"

        response1 = await client.delete(f"/books/{book_id}", headers=headers)
        response2 = await client.delete(f"/books/{book_id}", headers=headers)

    assert response1.status_code == 204
    assert response2.status_code == 204


@pytest.mark.asyncio
async def test_filter_by_status():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        headers = await get_auth_headers(client)

        await client.post("/books/", json={
            "title": "Available Book",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "year": 2020
        }, headers=headers)

        await client.post("/books/", json={
            "title": "Issued Book",
            "author": "Author",
            "description": "Description",
            "status": "issued",
            "year": 2021
        }, headers=headers)

        response = await client.get("/books/?status=available", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "available"


@pytest.mark.asyncio
async def test_sort_by_year():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        headers = await get_auth_headers(client)

        await client.post("/books/", json={
            "title": "New Book",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "year": 2023
        }, headers=headers)

        await client.post("/books/", json={
            "title": "Old Book",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "year": 2000
        }, headers=headers)

        response = await client.get("/books/?sort_by=year", headers=headers)

    assert response.status_code == 200
    assert response.json()[0]["year"] == 2000
