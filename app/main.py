from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles  # <-- ДОБАВЛЯЕМ
from app import bots, webhooks, auth_endpoints
from app.database import engine, Base
import os

# Создаём таблицы в БД
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Конструктор чат-ботов",
    description="Создавайте ботов для Telegram, MAX и других мессенджеров",
    version="0.1.0"
)

# Разрешаем CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем статические файлы (HTML, CSS, JS)
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# Подключаем роутеры
app.include_router(auth_endpoints.router)
app.include_router(bots.router)
app.include_router(webhooks.router)

@app.get("/")
async def root():
    return {"message": "Конструктор чат-ботов API", "docs": "/docs"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}