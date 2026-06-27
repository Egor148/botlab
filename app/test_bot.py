import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import json
from app.engine import BotEngine

# Возьмите сценарий из базы данных или вставьте вручную
scenario = {
    "blocks": {
        "start": {
            "id": "start",
            "type": "start",
            "next": "greeting"
        },
        "greeting": {
            "id": "greeting",
            "type": "message",
            "text": "🦷 Здравствуйте! Это клиника «Улыбка». Как вас зовут?",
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
            "options": ["Лечение", "Чистка", "Консультация"],
            "next_map": {
                "Лечение": "ask_time",
                "Чистка": "ask_time",
                "Консультация": "ask_time"
            }
        },
        "ask_time": {
            "id": "ask_time",
            "type": "question",
            "text": "Выберите удобное время:",
            "options": ["10:00", "12:00", "14:00"],
            "next_map": {
                "10:00": "final",
                "12:00": "final",
                "14:00": "final"
            }
        },
        "final": {
            "id": "final",
            "type": "final",
            "text": "{{user_name}}, вы записаны! Ждём вас 🦷"
        }
    }
}


def simulate():
    engine = BotEngine(scenario)
    current_block = "start"
    user_input = None
    step = 0

    print("=== ДИАЛОГ С БОТОМ ===\n")

    while step < 20:
        result = engine.process_step(current_block, user_input)

        if result.get("response"):
            print(f"🤖 Бот: {result['response']}\n")

        if result.get("is_finished", False):
            print("=== ДИАЛОГ ЗАВЕРШЕН ===")
            break

        current_block = result["next_block"]
        if not current_block:
            break

        # Имитация ввода пользователя
        if "name" in current_block:
            user_input = "Анна"
        elif "service" in current_block:
            user_input = "Лечение"
        elif "time" in current_block:
            user_input = "12:00"
        else:
            user_input = None

        step += 1

    print(f"\n📦 Собранные данные: {engine.variables}")


if __name__ == "__main__":
    simulate()