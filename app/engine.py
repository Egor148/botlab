from typing import Dict, Any, Optional, List
import json


class BotEngine:
    """
    Движок для обработки сценариев чат-бота.
    Поддерживает блоки: start, message, question, condition, final.
    """

    def __init__(self, scenario: Dict[str, Any]):
        """
        Инициализация движка сценарием.

        Args:
            scenario: Словарь вида {"blocks": {...}} из базы данных.
                     Пример:
                     {
                         "blocks": {
                             "start": {"id": "start", "type": "start", "next": "greeting"},
                             "greeting": {"id": "greeting", "type": "message", "text": "Привет!", "next": null}
                         }
                     }
        """
        self.blocks = scenario.get("blocks", {})
        self.variables = {}  # Хранит данные пользователя (имя, телефон и т.д.)
        self.history = []  # История посещенных блоков (для отладки)

    def process_step(self, block_id: str, user_input: Optional[str] = None) -> Dict[str, Any]:
        """
        Основной метод обработки шага.

        Args:
            block_id: ID текущего блока
            user_input: Текст от пользователя (для блоков question/condition)

        Returns:
            Dict с ключами:
                - "response": текст для отправки пользователю
                - "next_block": ID следующего блока (может быть None)
                - "is_finished": bool, завершен ли сценарий
        """
        block = self.blocks.get(block_id)
        if not block:
            return {
                "response": "❌ Ошибка: блок не найден. Пожалуйста, начните сначала.",
                "next_block": None,
                "is_finished": True
            }

        # Добавляем блок в историю
        self.history.append(block_id)

        # Защита от бесконечных циклов (максимум 50 шагов)
        if len(self.history) > 50:
            return {
                "response": "⚠️ Достигнут лимит шагов. Пожалуйста, начните сначала.",
                "next_block": None,
                "is_finished": True
            }

        block_type = block.get("type")

        # --- ОБРАБОТКА РАЗНЫХ ТИПОВ БЛОКОВ ---

        # 1. БЛОК "СТАРТ" — автоматический переход
        if block_type == "start":
            next_block = block.get("next")
            if not next_block:
                return {
                    "response": "⚠️ Сценарий не настроен. Обратитесь к администратору.",
                    "next_block": None,
                    "is_finished": True
                }
            # Рекурсивно обрабатываем следующий блок (без ввода пользователя)
            return self.process_step(next_block, None)

        # 2. БЛОК "СООБЩЕНИЕ" — просто отправляет текст
        elif block_type == "message":
            text = self._render_text(block.get("text", ""))
            next_block = block.get("next")
            is_finished = next_block is None

            return {
                "response": text,
                "next_block": next_block,
                "is_finished": is_finished
            }

        # 3. БЛОК "ВОПРОС" — с вариантами ответа (кнопки)
        elif block_type == "question":
            # Если пользователь ничего не ввел — показываем вопрос
            if user_input is None:
                text = self._render_text(block.get("text", ""))
                options = block.get("options", [])

                # Формируем красивый ответ с вариантами
                if options:
                    options_text = "\n".join([f"• {opt}" for opt in options])
                    full_response = f"{text}\n\n📌 Варианты:\n{options_text}"
                else:
                    full_response = text

                return {
                    "response": full_response,
                    "next_block": block_id,  # Остаемся на месте, ждем ответ
                    "is_finished": False
                }
            else:
                # Проверяем ответ пользователя
                options = block.get("options", [])
                next_map = block.get("next_map", {})

                # Ищем совпадение (точное или частичное)
                matched_option = None
                for opt in options:
                    if opt.lower() == user_input.lower().strip():
                        matched_option = opt
                        break

                # Если точного совпадения нет — ищем частичное
                if not matched_option:
                    for opt in options:
                        if opt.lower() in user_input.lower() or user_input.lower() in opt.lower():
                            matched_option = opt
                            break

                if matched_option and matched_option in next_map:
                    # Сохраняем ответ в переменные (для истории)
                    self.variables[f"answer_{block_id}"] = user_input

                    next_block = next_map[matched_option]
                    return {
                        "response": f"✅ Вы выбрали: {matched_option}",
                        "next_block": next_block,
                        "is_finished": False
                    }
                else:
                    # Ответ не распознан
                    options_text = ", ".join(options)
                    return {
                        "response": f"❌ Пожалуйста, выберите один из вариантов: {options_text}",
                        "next_block": block_id,  # Повторяем вопрос
                        "is_finished": False
                    }

        # 4. БЛОК "УСЛОВИЕ" — логическое ветвление (Да/Нет)
        elif block_type == "condition":
            if user_input is None:
                text = self._render_text(block.get("text", ""))
                return {
                    "response": f"{text}\n\n✅ Ответьте 'Да' или 'Нет'",
                    "next_block": block_id,
                    "is_finished": False
                }
            else:
                # Приводим к нижнему регистру
                user_input_lower = user_input.lower().strip()
                if user_input_lower in ["да", "д", "yes", "y", "+", "конечно", "ага"]:
                    next_block = block.get("next_yes") or block.get("next")
                    return {
                        "response": "✅ Принято!",
                        "next_block": next_block,
                        "is_finished": False
                    }
                elif user_input_lower in ["нет", "н", "no", "n", "-", "не", "неа"]:
                    next_block = block.get("next_no")
                    return {
                        "response": "❌ Принято!",
                        "next_block": next_block,
                        "is_finished": False
                    }
                else:
                    return {
                        "response": "❌ Пожалуйста, ответьте 'Да' или 'Нет'",
                        "next_block": block_id,
                        "is_finished": False
                    }

        # 5. БЛОК "СБОР ДАННЫХ" — сохраняет введенный текст в переменную
        elif block_type == "collect":
            if user_input is None:
                return {
                    "response": block.get("text", "Введите данные:"),
                    "next_block": block_id,
                    "is_finished": False
                }
            else:
                var_name = block.get("variable", "collected_data")
                self.variables[var_name] = user_input
                next_block = block.get("next")
                return {
                    "response": f"✅ Спасибо! Данные сохранены.",
                    "next_block": next_block,
                    "is_finished": False
                }

        # 6. БЛОК "ФИНАЛ" — завершение сценария
        elif block_type == "final":
            text = self._render_text(block.get("text", "Спасибо за обращение!"))
            return {
                "response": text,
                "next_block": None,
                "is_finished": True
            }

        # 7. Неизвестный тип
        else:
            return {
                "response": f"⚠️ Неизвестный тип блока: {block_type}",
                "next_block": None,
                "is_finished": True
            }

    # --- ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ---

    def set_variable(self, key: str, value: str) -> None:
        """Сохраняет переменную пользователя"""
        self.variables[key] = value

    def get_variable(self, key: str) -> Optional[str]:
        """Получает переменную пользователя"""
        return self.variables.get(key)

    def _render_text(self, text: str) -> str:
        """
        Подставляет переменные в текст.
        Пример: "Привет, {{name}}!" → "Привет, Анна!"
        """
        if not text:
            return ""

        result = text
        for key, value in self.variables.items():
            placeholder = f"{{{{{key}}}}}"  # {{name}}
            result = result.replace(placeholder, str(value))

        return result

    def get_history(self) -> List[str]:
        """Возвращает историю посещенных блоков"""
        return self.history.copy()

    def reset(self) -> None:
        """Сбрасывает состояние движка"""
        self.variables = {}
        self.history = []

    def get_scenario_summary(self) -> Dict[str, Any]:
        """Возвращает краткую информацию о сценарии"""
        block_count = len(self.blocks)
        block_types = {}
        for block in self.blocks.values():
            b_type = block.get("type", "unknown")
            block_types[b_type] = block_types.get(b_type, 0) + 1

        return {
            "total_blocks": block_count,
            "block_types": block_types,
            "has_start": "start" in self.blocks,
            "has_final": any(b.get("type") == "final" for b in self.blocks.values())
        }