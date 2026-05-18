from fastapi import FastAPI
from api.books import router as books_router
from auth.routes import router as auth_router
from database.db import create_tables

app = FastAPI(title="Library API Lab 6 Token Auth")

app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(books_router, prefix="/books", tags=["Books"])


@app.on_event("startup")
async def on_startup():
    await create_tables()


@app.get("/")
async def root():
    return {"message": "Library API Lab 6 Token Auth is running"}
