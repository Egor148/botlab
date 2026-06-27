from sqlalchemy import Column, Integer, String, JSON, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Bot(Base):
    __tablename__ = "bots"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)
    welcome_message = Column(String, default="Здравствуйте! Чем я могу помочь?")
    scenario = Column(JSON, default=dict)
    template = Column(String, nullable=True)  # <-- ДОБАВЛЯЕМ ПОЛЕ
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class UserState(Base):
    __tablename__ = "user_states"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    bot_id = Column(Integer, ForeignKey("bots.id"))
    current_block = Column(String)
    variables = Column(JSON, default=dict)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)