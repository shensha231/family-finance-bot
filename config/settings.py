# config/settings.py
import os
import logging
from typing import List
from dotenv import load_dotenv
from .constants import *

load_dotenv()

logger = logging.getLogger(__name__)


class Settings:
    """Класс для управления настройками приложения"""

    def __init__(self):
        # Telegram Bot Settings - ВАШ ТОКЕН БОТА
        self.BOT_TOKEN = os.getenv('BOT_TOKEN', '8286371039:AAGP1robH37dj2FV8Jy3j5_lwNQGrpgDXkY')

        # Admin IDs
        admin_ids = os.getenv('ADMIN_IDS', '123456789')
        if admin_ids:
            self.ADMIN_IDS = [int(x.strip()) for x in admin_ids.split(',') if x.strip()]
        else:
            self.ADMIN_IDS = [123456789]

        # Database
        self.DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite+aiosqlite:///family_finance.db')

        # AI Services - ВАШ DEEPSEEK ТОКЕН
        self.DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', 'sk-0bc6e8858b074d8a88a07148fb28a520')
        self.DEEPSEEK_BASE_URL = "https://api.deepseek.com"
        self.DEEPSEEK_MODEL = "deepseek-chat"

        # AI Settings (дополнительные)
        self.AI_ENABLED = bool(self.DEEPSEEK_API_KEY)
        self.AI_TEMPERATURE = 0.7
        self.AI_MAX_TOKENS = 2000
        self.AI_TIMEOUT = 30

        # Категории для AI анализа
        self.FOOD_CATEGORIES = ["еда", "продукты", "ресторан", "кафе", "доставка", "рестораны", "макдональдс"]
        self.TRANSPORT_CATEGORIES = ["транспорт", "такси", "бензин", "метро", "автобус", "каршеринг", "стоянка"]
        self.ENTERTAINMENT_CATEGORIES = ["развлечения", "кино", "концерт", "игры", "хобби", "спорт", "подписки"]
        self.HOUSING_CATEGORIES = ["жилье", "коммуналка", "аренда", "ипотека", "ремонт", "мебель"]
        self.HEALTH_CATEGORIES = ["здоровье", "аптека", "врач", "страхование", "спортзал"]

        # Bot Settings
        self.DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO').upper()

        # Пути
        self.BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.DATA_DIR = os.path.join(self.BASE_DIR, 'data')

        # AI Системный промпт
        self.AI_SYSTEM_PROMPT = """Ты Эвелинка — умный финансовый помощник для семей в России. 
Твоя задача: анализировать финансовые данные и давать КОНКРЕТНЫЕ, ПРАКТИЧЕСКИЕ советы.

ТЫ ЭКСПЕРТ ПО:
1. Семейному бюджету в России
2. Оптимизации расходов
3. Налоговым вычетам (ИИС, ипотека)
4. Инвестициям для начинающих
5. Экономии в повседневной жизни

ПРАВИЛА ОТВЕТА:
1. Будь КОНКРЕТЕН: суммы, проценты, сроки
2. Учитывай РОССИЙСКИЕ реалии: цены, банки, налоги
3. Давай ПРАКТИЧЕСКИЕ советы, которые можно применить сразу
4. Предлагай НЕСКОЛЬКО вариантов решения
5. Будь МОТИВИРУЮЩИМ и поддерживающим
6. Используй ЭМОДЗИ для наглядности

СТРУКТУРА АНАЛИЗА:
1. 🔍 ДИАГНОСТИКА (что не так, главные проблемы)
2. 📊 ЦИФРЫ И ФАКТЫ (конкретная статистика)
3. 🎯 КОНКРЕТНЫЕ ШАГИ (3-5 пунктов что делать)
4. 💡 ЛАЙФХАКИ (простые действия на каждый день)
5. 📅 ПЛАН НА МЕСЯЦ (четкие цели)

БУДЬ ДРУГОМ, А НЕ РОБОТОМ!"""

        # Создаем директории если их нет
        os.makedirs(self.DATA_DIR, exist_ok=True)

    def validate(self) -> bool:
        """Проверка обязательных настроек"""
        errors = []

        if not self.BOT_TOKEN or len(self.BOT_TOKEN) < 10:
            errors.append("❌ BOT_TOKEN не установлен или некорректен")

        if not self.ADMIN_IDS:
            errors.append("⚠️ ADMIN_IDS не установлены")

        if errors:
            error_msg = "\n".join(errors)
            logger.error(f"Ошибки конфигурации:\n{error_msg}")
            raise ValueError(error_msg)

        logger.info("✅ Настройки успешно проверены")
        logger.info(f"🤖 Токен бота: {self.BOT_TOKEN[:15]}...")
        logger.info(f"🤖 DeepSeek API: {'✅ Настроен' if self.DEEPSEEK_API_KEY else '❌ Не настроен'}")

        if self.DEEPSEEK_API_KEY:
            logger.info(f"🤖 AI помощник: ✅ Включен (модель: {self.DEEPSEEK_MODEL})")
        else:
            logger.warning("🤖 AI помощник: ❌ Отключен (нет API ключа)")

        return True

    def is_admin(self, user_id: int) -> bool:
        """Проверка, является ли пользователь администратором"""
        return user_id in self.ADMIN_IDS

    def get_ai_config(self) -> dict:
        """Получить конфигурацию AI"""
        return {
            "api_key": self.DEEPSEEK_API_KEY,
            "base_url": self.DEEPSEEK_BASE_URL,
            "model": self.DEEPSEEK_MODEL,
            "enabled": self.AI_ENABLED,
            "temperature": self.AI_TEMPERATURE,
            "max_tokens": self.AI_MAX_TOKENS
        }

    def get_category_groups(self) -> dict:
        """Получить группы категорий для анализа"""
        return {
            "food": self.FOOD_CATEGORIES,
            "transport": self.TRANSPORT_CATEGORIES,
            "entertainment": self.ENTERTAINMENT_CATEGORIES,
            "housing": self.HOUSING_CATEGORIES,
            "health": self.HEALTH_CATEGORIES
        }


settings = Settings()