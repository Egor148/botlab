from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum

# --- ДОБАВЛЯЕМ ENUM ДЛЯ ШАБЛОНОВ ---
class BotTemplate(str, Enum):
    """Доступные шаблоны для ботов"""
    stomatology = "stomatology"      # Стоматология
    flowers = "flowers"              # Цветочный магазин
    beauty = "beauty"                # Салон красоты
    lawyers = "lawyers"              # Юристы
    custom = "custom"                # Свой сценарий (пока пустой)

# --- СХЕМЫ ДЛЯ ПОЛЬЗОВАТЕЛЕЙ ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- СХЕМЫ ДЛЯ БОТОВ ---
class BotCreate(BaseModel):
    name: str
    welcome_message: Optional[str] = "Здравствуйте! Чем я могу помочь?"
    template: BotTemplate = BotTemplate.custom  # Выбор шаблона

class BotUpdate(BaseModel):
    name: Optional[str] = None
    welcome_message: Optional[str] = None
    scenario: Optional[Dict[str, Any]] = None

class BotResponse(BaseModel):
    id: int
    user_id: int
    name: str
    welcome_message: str
    scenario: Dict[str, Any]
    template: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# --- СХЕМЫ ДЛЯ СОСТОЯНИЯ ПОЛЬЗОВАТЕЛЯ ---
class UserStateResponse(BaseModel):
    user_id: str
    bot_id: int
    current_block: str
    variables: Dict[str, Any]
    updated_at: datetime

# --- СХЕМЫ ДЛЯ ВЕБХУКОВ ---
class WebhookRequest(BaseModel):
    message: str
    user_id: str
    bot_id: int

class WebhookResponse(BaseModel):
    response: str
    is_finished: bool