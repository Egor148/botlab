import csv
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def save_to_csv(data: dict, filename: str = "appointments.csv"):
    filepath = os.path.join(os.path.dirname(os.path.dirname(__file__)), filename)

    logger.info(f"📁 Сохраняем в: {filepath}")
    logger.info(f"📊 Данные: {data}")

    file_exists = os.path.isfile(filepath)

    try:
        # Используем UTF-8 с BOM для Excel
        with open(filepath, mode='a', newline='', encoding='utf-8-sig') as file:
            writer = csv.writer(file, delimiter=';')

            if not file_exists:
                writer.writerow([
                    "Дата", "Время записи", "Имя", "Телефон",
                    "Услуга", "Статус", "Менеджер"
                ])
                logger.info("📄 Создан новый CSV-файл с заголовками")

            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M"),
                data.get("time", ""),
                data.get("name", ""),
                data.get("phone", ""),
                data.get("service", ""),
                "Новая",
                ""
            ])

        logger.info(f"✅ Данные сохранены в {filename}")
        return True
    except Exception as e:
        logger.error(f"❌ Ошибка сохранения в CSV: {e}")
        return False


# Функция для сохранения в Google Sheets (заглушка, потом добавим)
def save_to_google_sheets(data: dict):
    """
    Сохраняет данные в Google Sheets.
    Пока заглушка — позже добавим реальную интеграцию.
    """
    # Здесь будет код для Google Sheets API
    print("📊 Сохранение в Google Sheets (в разработке)")
    return True


# Функция для экспорта всех данных в Excel
def export_all_to_csv(bots_data: list, filename: str = "all_appointments.csv"):
    """
    Экспортирует все данные из базы в CSV.
    """
    filepath = os.path.join(os.path.dirname(os.path.dirname(__file__)), filename)

    try:
        with open(filepath, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([
                "ID", "Имя", "Телефон", "Услуга",
                "Время записи", "Дата создания", "Статус"
            ])

            for row in bots_data:
                writer.writerow([
                    row.get("id", ""),
                    row.get("name", ""),
                    row.get("phone", ""),
                    row.get("service", ""),
                    row.get("time", ""),
                    row.get("created_at", ""),
                    row.get("status", "Новая")
                ])

        logger.info(f"✅ Все данные экспортированы в {filename}")
        return True
    except Exception as e:
        logger.error(f"❌ Ошибка экспорта: {e}")
        return False