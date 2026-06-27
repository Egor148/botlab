from sqlalchemy.orm import Session
from app import models, schemas
from typing import Optional, Dict, Any


# --- ПОЛЬЗОВАТЕЛИ ---
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user: schemas.UserCreate, hashed_password: str):
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# --- БОТЫ ---
def get_bots_by_user(db: Session, user_id: int):
    return db.query(models.Bot).filter(models.Bot.user_id == user_id).all()

def get_user_by_id(db: Session, user_id: int):
    """Получить пользователя по ID"""
    return db.query(models.User).filter(models.User.id == user_id).first()
def get_bot_by_id(db: Session, bot_id: int, user_id: int):
    return db.query(models.Bot).filter(
        models.Bot.id == bot_id,
        models.Bot.user_id == user_id
    ).first()


def create_bot(db: Session, user_id: int, bot: schemas.BotCreate):
    # Создаём базовый сценарий с одним блоком "start"
    default_scenario = {
        "blocks": {
            "start": {
                "id": "start",
                "type": "start",
                "next": "welcome"
            },
            "welcome": {
                "id": "welcome",
                "type": "message",
                "text": bot.welcome_message or "Здравствуйте! Чем я могу помочь?",
                "next": None
            }
        }
    }

    db_bot = models.Bot(
        user_id=user_id,
        name=bot.name,
        welcome_message=bot.welcome_message,
        scenario=default_scenario,
        template = bot.template.value if bot.template else None  # <-- ДОБАВЛЯЕМ
    )
    db.add(db_bot)
    db.commit()
    db.refresh(db_bot)
    return db_bot


def update_bot_scenario(db: Session, bot_id: int, user_id: int, scenario: Dict[str, Any]):
    bot = get_bot_by_id(db, bot_id, user_id)
    if bot:
        bot.scenario = scenario
        db.commit()
        db.refresh(bot)
    return bot


def delete_bot(db: Session, bot_id: int, user_id: int):
    bot = get_bot_by_id(db, bot_id, user_id)
    if bot:
        db.delete(bot)
        db.commit()
        return True
    return False


# --- СОСТОЯНИЯ ПОЛЬЗОВАТЕЛЕЙ (для вебхуков) ---
def get_user_state(db: Session, user_id: str, bot_id: int):
    return db.query(models.UserState).filter(
        models.UserState.user_id == user_id,
        models.UserState.bot_id == bot_id
    ).first()


def create_or_update_user_state(db: Session, user_id: str, bot_id: int, current_block: str,
                                variables: Dict[str, Any] = None):
    state = get_user_state(db, user_id, bot_id)
    if state:
        state.current_block = current_block
        if variables is not None:
            state.variables = variables
        db.commit()
        db.refresh(state)
    else:
        state = models.UserState(
            user_id=user_id,
            bot_id=bot_id,
            current_block=current_block,
            variables=variables or {}
        )
        db.add(state)
        db.commit()
        db.refresh(state)
    return state