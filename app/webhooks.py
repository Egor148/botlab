from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app import crud, schemas, engine as bot_engine
from app.database import get_db
from app.exporter import save_to_csv
import requests
import json
import os
import logging

# Настраиваем логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhook", tags=["webhook"])

# Получаем токен из переменных окружения
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN:
    logger.warning("⚠️ TELEGRAM_TOKEN не установлен! Бот не будет работать в Telegram.")


def send_telegram_message(chat_id: str, text: str):
    """Отправить сообщение в Telegram"""
    if not TELEGRAM_TOKEN:
        logger.error("❌ TELEGRAM_TOKEN не установлен")
        return None

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            logger.info(f"✅ Сообщение отправлено в Telegram: {chat_id}")
        else:
            logger.error(f"❌ Ошибка отправки: {response.text}")
        return response.json()
    except Exception as e:
        logger.error(f"❌ Ошибка отправки в Telegram: {e}")
        return None


@router.post("/telegram/{bot_id}")
async def telegram_webhook(
        bot_id: int,
        request: Request,
        db: Session = Depends(get_db)
):
    """
    Вебхук для Telegram.
    Сюда Telegram будет отправлять все сообщения от пользователей.
    """
    # 1. Получаем данные от Telegram
    try:
        data = await request.json()
        logger.info(f"📩 Получено сообщение от Telegram: {data}")
    except Exception as e:
        logger.error(f"❌ Ошибка парсинга JSON: {e}")
        return {"ok": False, "error": "Invalid JSON"}

    # 2. Проверяем, что это сообщение от пользователя
    if "message" not in data:
        logger.info("⏩ Пропускаем не-сообщение")
        return {"ok": True}

    message = data["message"]
    chat_id = str(message["chat"]["id"])

    # Определяем, что прислал пользователь: текст или что-то другое
    user_text = ""
    if "text" in message:
        user_text = message["text"]
    elif "callback_query" in data:
        # Для кнопок (inline-клавиатура)
        user_text = data["callback_query"]["data"]
        chat_id = str(data["callback_query"]["message"]["chat"]["id"])
    else:
        # Если пользователь прислал фото, голосовое и т.д.
        user_text = "📎 Получено вложение"

    # 3. Получаем бота из БД
    bot = crud.get_bot_by_id(db, bot_id, user_id=None)  # Временно без проверки user_id
    if not bot:
        logger.error(f"❌ Бот с ID {bot_id} не найден")
        send_telegram_message(chat_id, "❌ Бот не найден. Обратитесь к администратору.")
        return {"ok": False, "error": "Bot not found"}

    # 4. Получаем или создаём состояние пользователя
    state = crud.get_user_state(db, chat_id, bot_id)
    if not state:
        # Новый пользователь — начинаем с блока "start"
        state = crud.create_or_update_user_state(
            db, chat_id, bot_id, "start", {}
        )
        logger.info(f"🆕 Новый пользователь: {chat_id}")

    # 5. Создаём движок и обрабатываем шаг
    engine = bot_engine.BotEngine(bot.scenario)
    engine.variables = state.variables or {}

    try:
        result = engine.process_step(state.current_block, user_text)
        logger.info(f"🔄 Шаг: {state.current_block} -> {result.get('next_block')}")
    except Exception as e:
        logger.error(f"❌ Ошибка в движке: {e}")
        send_telegram_message(chat_id, "⚠️ Произошла ошибка. Попробуйте позже.")
        return {"ok": False, "error": str(e)}

    # 6. Сохраняем новое состояние
    crud.create_or_update_user_state(
        db,
        chat_id,
        bot_id,
        result.get("next_block") or "finished",
        engine.variables
    )

    # 7. Отправляем ответ
    response_text = result.get("response", "")
    if response_text:
        send_telegram_message(chat_id, response_text)

    # 8. Если сценарий завершён — сохраняем данные в CSV/Excel
    if result.get("is_finished", False):
        # Собираем данные пользователя
        data = engine.get_collected_data(["user_name", "user_phone", "user_service", "user_time"])
        if data:
            export_data = {
                "name": data.get("user_name", ""),
                "phone": data.get("user_phone", ""),
                "service": data.get("user_service", ""),
                "time": data.get("user_time", "")
            }
            # Сохраняем в CSV
            try:
                save_to_csv(export_data)
                logger.info(f"📊 Данные сохранены: {export_data}")
            except Exception as e:
                logger.error(f"❌ Ошибка сохранения в CSV: {e}")

        # Отправляем финальное сообщение с контактами
        send_telegram_message(
            chat_id,
            "✅ Спасибо! Ваша заявка принята. Наши менеджеры свяжутся с вами в ближайшее время."
        )

    return {"ok": True}


@router.get("/telegram/setup")
async def setup_telegram_webhook():
    """
    Эндпоинт для настройки вебхука Telegram.
    Нужно заменить YOUR_WEBHOOK_URL на реальный URL вашего сервера.
    """
    if not TELEGRAM_TOKEN:
        return {"status": "error", "error": "TELEGRAM_TOKEN не установлен"}

    # Используйте ваш реальный URL (через ngrok или ваш домен)
    # Пример: https://abc123.ngrok.io/webhook/telegram/1
    webhook_url = "https://YOUR_DOMAIN.com/webhook/telegram/YOUR_BOT_ID"

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/setWebhook?url={webhook_url}"

    try:
        response = requests.get(url)
        logger.info(f"📡 Настройка вебхука: {response.json()}")
        return {"status": "ok", "response": response.json()}
    except Exception as e:
        logger.error(f"❌ Ошибка настройки вебхука: {e}")
        return {"status": "error", "error": str(e)}


@router.get("/telegram/webhook_info")
async def get_webhook_info():
    """Получить информацию о текущем вебхуке"""
    if not TELEGRAM_TOKEN:
        return {"status": "error", "error": "TELEGRAM_TOKEN не установлен"}

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getWebhookInfo"
    try:
        response = requests.get(url)
        return response.json()
    except Exception as e:
        return {"status": "error", "error": str(e)}


@router.get("/telegram/setup_ngrok")
async def setup_ngrok_webhook(ngrok_url: str, bot_id: int):
    """
    Быстрая настройка вебхука через ngrok.
    Пример: /webhook/telegram/setup_ngrok?ngrok_url=https://abc123.ngrok.io&bot_id=1
    """
    if not TELEGRAM_TOKEN:
        return {"status": "error", "error": "TELEGRAM_TOKEN не установлен"}

    webhook_url = f"{ngrok_url}/webhook/telegram/{bot_id}"
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/setWebhook?url={webhook_url}"

    try:
        response = requests.get(url)
        logger.info(f"📡 Настройка ngrok вебхука: {response.json()}")
        return {"status": "ok", "response": response.json(), "webhook_url": webhook_url}
    except Exception as e:
        logger.error(f"❌ Ошибка настройки ngrok вебхука: {e}")
        return {"status": "error", "error": str(e)}