"""
Готовые шаблоны сценариев для разных ниш.
Каждый шаблон — это готовый JSON-сценарий.
"""

STOMATOLOGY_TEMPLATE = {
    "blocks": {
        "start": {"id": "start", "type": "start", "next": "greeting"},
        "greeting": {
            "id": "greeting",
            "type": "message",
            "text": "🦷 Здравствуйте! Это стоматологическая клиника «Улыбка». Я помогу вам записаться на приём.",
            "next": "ask_name"
        },
        "ask_name": {
            "id": "ask_name",
            "type": "collect",
            "text": "Как к вам обращаться?",
            "variable": "user_name",
            "next": "ask_phone"
        },
        "ask_phone": {
            "id": "ask_phone",
            "type": "collect",
            "text": "Ваш номер телефона для связи:",
            "variable": "user_phone",
            "next": "ask_service"
        },
        "ask_service": {
            "id": "ask_service",
            "type": "question",
            "text": "Какую услугу вы ищете?",
            "options": ["Лечение зубов", "Профессиональная чистка", "Имплантация", "Консультация"],
            "next_map": {
                "Лечение зубов": "ask_time",
                "Профессиональная чистка": "ask_time",
                "Имплантация": "ask_time",
                "Консультация": "ask_time"
            }
        },
        "ask_time": {
            "id": "ask_time",
            "type": "question",
            "text": "Выберите удобное время для визита:",
            "options": ["9:00", "11:00", "13:00", "15:00", "17:00"],
            "next_map": {
                "9:00": "final",
                "11:00": "final",
                "13:00": "final",
                "15:00": "final",
                "17:00": "final"
            }
        },
        "final": {
            "id": "final",
            "type": "final",
            "text": "{{user_name}}, спасибо! Вы записаны в стоматологию на {{user_service}} в {{user_time}}. Мы ждём вас по адресу: ул. Центральная, д. 10. 🦷"
        }
    }
}

FLOWERS_TEMPLATE = {
    "blocks": {
        "start": {"id": "start", "type": "start", "next": "greeting"},
        "greeting": {
            "id": "greeting",
            "type": "message",
            "text": "🌺 Здравствуйте! Это цветочный магазин «Букет». Я помогу вам выбрать и заказать цветы.",
            "next": "ask_name"
        },
        "ask_name": {
            "id": "ask_name",
            "type": "collect",
            "text": "Как к вам обращаться?",
            "variable": "user_name",
            "next": "ask_phone"
        },
        "ask_phone": {
            "id": "ask_phone",
            "type": "collect",
            "text": "Ваш номер телефона для связи:",
            "variable": "user_phone",
            "next": "ask_occasion"
        },
        "ask_occasion": {
            "id": "ask_occasion",
            "type": "question",
            "text": "По какому поводу вы ищете букет?",
            "options": ["Свадьба", "День рождения", "Просто так", "Бизнес-подарок"],
            "next_map": {
                "Свадьба": "ask_budget",
                "День рождения": "ask_budget",
                "Просто так": "ask_budget",
                "Бизнес-подарок": "ask_budget"
            }
        },
        "ask_budget": {
            "id": "ask_budget",
            "type": "question",
            "text": "Какой бюджет на букет?",
            "options": ["До 2000 руб", "2000-5000 руб", "5000-10000 руб", "10000+ руб"],
            "next_map": {
                "До 2000 руб": "final",
                "2000-5000 руб": "final",
                "5000-10000 руб": "final",
                "10000+ руб": "final"
            }
        },
        "final": {
            "id": "final",
            "type": "final",
            "text": "{{user_name}}, спасибо за заказ! Мы подберём для вас букет к {{user_occasion}} с бюджетом {{user_budget}}. Ожидайте звонка от нашего флориста. 🌺"
        }
    }
}

BEAUTY_TEMPLATE = {
    "blocks": {
        "start": {"id": "start", "type": "start", "next": "greeting"},
        "greeting": {
            "id": "greeting",
            "type": "message",
            "text": "💅 Здравствуйте! Это салон красоты «Лак». Я помогу вам записаться на процедуры.",
            "next": "ask_name"
        },
        "ask_name": {
            "id": "ask_name",
            "type": "collect",
            "text": "Как к вам обращаться?",
            "variable": "user_name",
            "next": "ask_phone"
        },
        "ask_phone": {
            "id": "ask_phone",
            "type": "collect",
            "text": "Ваш номер телефона для связи:",
            "variable": "user_phone",
            "next": "ask_service"
        },
        "ask_service": {
            "id": "ask_service",
            "type": "question",
            "text": "Какую услугу вы ищете?",
            "options": ["Маникюр", "Педикюр", "Стрижка", "Окрашивание", "Укладка"],
            "next_map": {
                "Маникюр": "ask_time",
                "Педикюр": "ask_time",
                "Стрижка": "ask_time",
                "Окрашивание": "ask_time",
                "Укладка": "ask_time"
            }
        },
        "ask_time": {
            "id": "ask_time",
            "type": "question",
            "text": "Выберите удобное время:",
            "options": ["10:00", "12:00", "14:00", "16:00", "18:00"],
            "next_map": {
                "10:00": "final",
                "12:00": "final",
                "14:00": "final",
                "16:00": "final",
                "18:00": "final"
            }
        },
        "final": {
            "id": "final",
            "type": "final",
            "text": "{{user_name}}, спасибо! Вы записаны в салон красоты на {{user_service}} в {{user_time}}. Ждём вас! 💅"
        }
    }
}

LAWYERS_TEMPLATE = {
    "blocks": {
        "start": {"id": "start", "type": "start", "next": "greeting"},
        "greeting": {
            "id": "greeting",
            "type": "message",
            "text": "⚖️ Здравствуйте! Это юридическая консультация. Я помогу вам получить консультацию юриста.",
            "next": "ask_name"
        },
        "ask_name": {
            "id": "ask_name",
            "type": "collect",
            "text": "Как к вам обращаться?",
            "variable": "user_name",
            "next": "ask_phone"
        },
        "ask_phone": {
            "id": "ask_phone",
            "type": "collect",
            "text": "Ваш номер телефона для связи:",
            "variable": "user_phone",
            "next": "ask_problem"
        },
        "ask_problem": {
            "id": "ask_problem",
            "type": "question",
            "text": "Какая у вас проблема?",
            "options": ["Семейное право", "Трудовое право", "Недвижимость", "Кредиты и долги", "Наследство"],
            "next_map": {
                "Семейное право": "ask_time",
                "Трудовое право": "ask_time",
                "Недвижимость": "ask_time",
                "Кредиты и долги": "ask_time",
                "Наследство": "ask_time"
            }
        },
        "ask_time": {
            "id": "ask_time",
            "type": "question",
            "text": "Выберите удобное время для консультации:",
            "options": ["Завтра 10:00", "Завтра 14:00", "Послезавтра 10:00", "Послезавтра 15:00"],
            "next_map": {
                "Завтра 10:00": "final",
                "Завтра 14:00": "final",
                "Послезавтра 10:00": "final",
                "Послезавтра 15:00": "final"
            }
        },
        "final": {
            "id": "final",
            "type": "final",
            "text": "{{user_name}}, спасибо! Ваша консультация по {{user_problem}} запланирована на {{user_time}}. Юрист свяжется с вами. ⚖️"
        }
    }
}

# Словарь для быстрого доступа к шаблонам
TEMPLATES = {
    "stomatology": STOMATOLOGY_TEMPLATE,
    "flowers": FLOWERS_TEMPLATE,
    "beauty": BEAUTY_TEMPLATE,
    "lawyers": LAWYERS_TEMPLATE,
}