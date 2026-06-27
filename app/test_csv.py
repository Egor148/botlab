import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.exporter import save_to_csv

# Тестовые данные
test_data = {
    "name": "Анна Тестова",
    "phone": "+79111234567",
    "service": "Лечение",
    "time": "12:00"
}

print("📊 Тестируем сохранение в CSV...")
result = save_to_csv(test_data)

if result:
    print("✅ CSV создан! Проверьте файл appointments.csv в корне проекта")
else:
    print("❌ Ошибка при создании CSV")
