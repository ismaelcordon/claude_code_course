"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from .api.todos import router as todos_router
from .database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="Todo List API",
    description="A simple REST API for managing a to-do list, built with FastAPI and SQLite (no ORM).",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(todos_router)


@app.get("/", include_in_schema=False)
def root() -> dict[str, str]:
    return {"message": "Todo List API is running. Visit /docs for the interactive documentation."}
