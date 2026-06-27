from app.engine import BotEngine
import json

# 1. Создаем тестовый сценарий (вручную)
scenario = {
    "blocks": {
        "start": {"id": "start", "type": "start", "next": "greeting"},
        "greeting": {
            "id": "greeting",
            "type": "message",
            "text": "👋 Привет! Я бот-помощник. Нажми 'Далее', чтобы продолжить.",
            "next": "ask_name"
        },
        "ask_name": {
            "id": "ask_name",
            "type": "collect",
            "text": "Как к вам обращаться?",
            "variable": "user_name",
            "next": "ask_service"
        },
        "ask_service": {
            "id": "ask_service",
            "type": "question",
            "text": "Какую услугу вы ищете?",
            "options": ["Консультация", "Лечение", "Запись на прием"],
            "next_map": {
                "Консультация": "final_consult",
                "Лечение": "final_treatment",
                "Запись на прием": "final_appointment"
            }
        },
        "final_consult": {
            "id": "final_consult",
            "type": "final",
            "text": "{{user_name}}, спасибо! Мы свяжемся с вами для консультации."
        },
        "final_treatment": {
            "id": "final_treatment",
            "type": "final",
            "text": "{{user_name}}, отлично! Мы подберем для вас лучшее лечение."
        },
        "final_appointment": {
            "id": "final_appointment",
            "type": "final",
            "text": "{{user_name}}, мы ждем вас на прием!"
        }
    }
}

# 2. Создаем движок
engine = BotEngine(scenario)


# 3. Имитируем диалог
def simulate_dialog():
    current_block = "start"
    user_input = None
    step = 0

    print("=== НАЧАЛО ДИАЛОГА ===\n")

    while step < 20:
        result = engine.process_step(current_block, user_input)
        print(f"🤖 Бот: {result['response']}\n")

        if result.get("is_finished", False):
            print("=== ДИАЛОГ ЗАВЕРШЕН ===")
            break

        current_block = result["next_block"]
        if not current_block:
            break

        # Имитация ввода пользователя
        if current_block in ["ask_name", "ask_service"]:
            if current_block == "ask_name":
                user_input = "Анна"
            else:
                user_input = "Консультация"
        else:
            user_input = None

        step += 1


# 4. Запускаем тест
simulate_dialog()

# 5. Выводим итоговые переменные
print(f"\n📦 Собранные данные: {engine.variables}")
print(f"📜 История шагов: {engine.history}")