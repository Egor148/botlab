from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app import crud, schemas, models
from app.database import get_db
from app.auth import get_current_user
from app.templates import TEMPLATES  # <-- ИМПОРТИРУЕМ ШАБЛОНЫ

router = APIRouter(prefix="/bots", tags=["bots"])


@router.get("/templates")
async def get_templates():
    """Получить список доступных шаблонов"""
    return {
        "templates": [
            {"id": "stomatology", "name": "Стоматология 🦷", "description": "Запись к врачу"},
            {"id": "flowers", "name": "Цветочный магазин 🌺", "description": "Приём заказов на цветы"},
            {"id": "beauty", "name": "Салон красоты 💅", "description": "Запись на услуги"},
            {"id": "lawyers", "name": "Юридическая консультация ⚖️", "description": "Сбор заявок"},
            {"id": "custom", "name": "Свой сценарий ⚙️", "description": "Пустой шаблон для создания с нуля"}
        ]
    }


@router.post("/", response_model=schemas.BotResponse)
async def create_bot(
        bot_data: schemas.BotCreate,  # <-- ИЗМЕНИЛИ С "bot" НА "bot_data"
        current_user: models.User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Создать нового бота с выбором шаблона"""

    # 1. Базовый сценарий (по умолчанию)
    scenario = {
        "blocks": {
            "start": {
                "id": "start",
                "type": "start",
                "next": "welcome"
            },
            "welcome": {
                "id": "welcome",
                "type": "message",
                "text": bot_data.welcome_message or "Здравствуйте! Чем я могу помочь?",
                "next": None
            }
        }
    }

    # 2. Если выбран шаблон — загружаем его
    if bot_data.template and bot_data.template != "custom":
        template_scenario = TEMPLATES.get(bot_data.template)
        if template_scenario:
            scenario = template_scenario
            # Обновляем приветственное сообщение (если нужно)
            if bot_data.welcome_message:
                blocks = scenario.get("blocks", {})
                for block_id, block in blocks.items():
                    if block.get("type") == "message" and "welcome" in block_id:
                        block["text"] = bot_data.welcome_message
                        break

    # 3. Создаём бота
    db_bot = models.Bot(
        user_id=current_user.id,
        name=bot_data.name,
        welcome_message=bot_data.welcome_message,
        scenario=scenario
    )
    db.add(db_bot)
    db.commit()
    db.refresh(db_bot)
    return db_bot


@router.get("/", response_model=List[schemas.BotResponse])
async def get_bots(
        current_user: models.User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Получить список всех ботов пользователя"""
    return crud.get_bots_by_user(db, current_user.id)


@router.get("/{bot_id}", response_model=schemas.BotResponse)
async def get_bot(
        bot_id: int,
        current_user: models.User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Получить информацию о конкретном боте"""
    bot = crud.get_bot_by_id(db, bot_id, current_user.id)
    if not bot:
        raise HTTPException(status_code=404, detail="Бот не найден")
    return bot


@router.put("/{bot_id}/scenario")
async def update_bot_scenario(
        bot_id: int,
        scenario: dict,
        current_user: models.User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Обновить сценарий бота"""
    bot = crud.update_bot_scenario(db, bot_id, current_user.id, scenario)
    if not bot:
        raise HTTPException(status_code=404, detail="Бот не найден")
    return {"message": "Сценарий обновлён", "bot_id": bot_id}


@router.delete("/{bot_id}")
async def delete_bot(
        bot_id: int,
        current_user: models.User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Удалить бота"""
    success = crud.delete_bot(db, bot_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Бот не найден")
    return {"message": "Бот удалён"}