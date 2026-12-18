from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from pathlib import Path
from fastapi.staticfiles import StaticFiles

from app.infrastructure.database import async_session_factory
from app.infrastructure.models import ServiceORM
from app.presentation.router import router

INITIAL_SERVICES = [
    {"title": "Профессиональная фотосъемка объекта для рекламы", "price": 5000},
    {"title": "Подготовка продающего текста", "price": 1000},
    {"title": "Размещение объявления на площадках", "price": 2000},
    {"title": "Организация показов", "price": 10000},
    {"title": "Проверка юридической чистоты", "price": 2000},
    {"title": "Помощь в переговорах", "price": 2500},
    {"title": "Полное сопровождение сделки", "price": 5000},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Таблицы теперь создает Alembic; здесь оставляем только начальное заполнение услуг
    async with async_session_factory() as session:
        existing = await session.scalar(select(ServiceORM).limit(1))
        if not existing:
            session.add_all([ServiceORM(**item) for item in INITIAL_SERVICES])
            await session.commit()
    yield


app = FastAPI(
    title="Сервис «Без Агентства» API",
    description="Бэкенд конструктора риелторских услуг",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

# Раздача собранного React-фронтенда на главной странице "/"
static_dir = Path(__file__).resolve().parent.parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")
