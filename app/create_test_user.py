import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app import crud, schemas, auth


def create_user():
    db = SessionLocal()
    try:
        # Проверяем, есть ли пользователь
        user = crud.get_user_by_email(db, "test@example.com")
        if user:
            print(f"✅ Тестовый пользователь уже существует: {user.email} (ID: {user.id})")
            return

        # Создаём пользователя
        hashed_password = auth.get_password_hash("test123")
        user = crud.create_user(
            db,
            schemas.UserCreate(email="test@example.com", password="test123"),
            hashed_password
        )
        print(f"✅ Создан пользователь: {user.email} (ID: {user.id})")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    create_user()