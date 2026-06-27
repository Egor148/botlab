from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from app import crud, schemas, models
from app.database import get_db
from app.config import settings
from app.auth import get_password_hash, verify_password, create_access_token, get_current_user  # <-- ПРАВИЛЬНЫЙ ИМПОРТ

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UserResponse)
async def register(
        user_data: schemas.UserCreate,
        db: Session = Depends(get_db)
):
    """Регистрация нового пользователя"""
    existing_user = crud.get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким email уже существует"
        )
    # Ограничиваем длину пароля (для bcrypt)
    password = user_data.password[:72]

    hashed_password = get_password_hash(password)
    user = crud.create_user(db, user_data, hashed_password)
    return user


@router.post("/login")
async def login(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: Session = Depends(get_db)
):
    """Вход в систему (получение JWT токена)"""
    user = crud.get_user_by_email(db, form_data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль"
        )

    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль"
        )

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email
    }


@router.get("/me", response_model=schemas.UserResponse)
async def get_current_user_info(
        current_user: models.User = Depends(get_current_user)
):
    """Получить информацию о текущем пользователе"""
    return current_user