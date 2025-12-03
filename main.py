# main.py
import asyncio
import logging
import sys
from pathlib import Path

# Добавляем путь к проекту для импортов
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from config.settings import settings
from database.db import Database
from bot.core.middlewares import DatabaseMiddleware, ThrottlingMiddleware, UserDataMiddleware
from bot.core.handlers import router as core_router
from handlers import get_all_routers

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("bot.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


async def main():
    """Основная функция запуска бота"""
    try:
        # Проверяем настройки
        logger.info("🔧 Проверка настроек...")
        settings.validate()

        logger.info("🤖 Запуск Family Finance Bot...")
        logger.info(f"Токен бота: {settings.BOT_TOKEN[:10]}...")

        # Проверяем AI настройки
        if settings.DEEPSEEK_API_KEY:
            logger.info(f"🤖 DeepSeek API: ✅ Настроен ({settings.DEEPSEEK_API_KEY[:15]}...)")
            logger.info(f"🤖 AI помощник: ✅ Включен")
        else:
            logger.warning("🤖 DeepSeek API: ❌ Не настроен")
            logger.warning("🤖 AI помощник: ❌ Отключен (добавьте DEEPSEEK_API_KEY в .env)")

        # Инициализация базы данных
        logger.info("🗄️ Инициализация базы данных...")
        db = Database(settings.DATABASE_URL)
        await db.init_db()
        logger.info("✅ База данных инициализирована")

        # Инициализация бота с очисткой вебхука
        bot = Bot(
            token=settings.BOT_TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML)
        )

        # ОЧИСТКА ВЕБХУКА
        logger.info("🔄 Очистка вебхука...")
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("✅ Вебхук очищен")

        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)

        # Регистрация middleware
        dp.update.middleware(DatabaseMiddleware(db))
        dp.update.middleware(ThrottlingMiddleware())
        dp.update.middleware(UserDataMiddleware())

        # Регистрация роутеров
        logger.info("🔄 Регистрация роутеров...")

        # Основной роутер
        dp.include_router(core_router)
        logger.info("✅ Зарегистрирован core_router")

        # Все остальные роутеры из handlers
        logger.info("📦 Загрузка всех роутеров через get_all_routers()...")
        routers = get_all_routers()

        if not routers:
            logger.warning("⚠️ Функция get_all_routers() вернула пустой список!")
            logger.warning("Проверьте handlers/__init__.py и наличие файлов обработчиков")

        # Регистрируем каждый роутер с детальным логированием
        registered_count = 0
        for router in routers:
            try:
                router_name = router.__class__.__name__
                dp.include_router(router)
                logger.info(f"✅ Зарегистрирован роутер: {router_name}")
                registered_count += 1

                # Логируем фильтры для AI роутера
                if "ai" in router_name.lower() or "advice" in router_name.lower():
                    logger.info(f"   🧠 AI роутер '{router_name}' содержит фильтры:")
                    for filter in router.message.handlers:
                        logger.info(f"     - {filter}")

            except Exception as e:
                logger.error(f"❌ Ошибка при регистрации роутера: {e}")

        logger.info(f"📊 Всего зарегистрировано {registered_count + 1} роутеров")

        # Проверяем наличие AI обработчиков
        ai_handlers_found = False
        for router in routers:
            router_name = router.__class__.__name__.lower()
            if "ai" in router_name or "advice" in router_name:
                ai_handlers_found = True
                logger.info(f"🎯 Найден AI обработчик: {router.__class__.__name__}")

        if not ai_handlers_found:
            logger.warning("⚠️ AI обработчики не найдены!")
            logger.warning("Проверьте наличие файла handlers/ai_advice_handlers.py")

        logger.info("🚀 Запуск бота...")
        logger.info("""
        ========================================
        ✅ Бот запущен и готов к работе!

        📱 Откройте Telegram и найдите бота:
        https://t.me/FamilyFinanceBudgetBot

        💡 Доступные функции:
        • 💰 Учет доходов и расходов
        • 👨‍👩‍👧‍👦 Семейный бюджет
        • 🎯 Финансовые цели
        • 📊 Аналитика и отчеты
        • 🤖 AI-помощник (если настроен API ключ)

        🎮 Основные команды:
        /start - Главное меню
        /help - Справка
        /ai - AI финансовый помощник 🤖
        /advice - Базовые советы

        🏦 Управляйте семейным бюджетом с AI-помощником!
        ========================================
        """)

        # Запуск polling
        logger.info("📡 Начинаю polling...")
        await dp.start_polling(bot)

    except Exception as e:
        logger.error(f"❌ Критическая ошибка при запуске: {e}", exc_info=True)
        raise
    finally:
        logger.info("🛑 Бот остановлен")
        # Закрытие соединения с БД (если нужно)
        try:
            await db.close()
        except:
            pass


def check_ai_dependencies():
    """Проверяем зависимости для AI"""
    logger.info("🔍 Проверка зависимостей для AI...")

    try:
        import openai
        logger.info(f"✅ OpenAI библиотека: версия {openai.__version__}")

        # Проверяем совместимость версии
        if openai.__version__.startswith('1.'):
            logger.info("✅ Версия OpenAI совместима с DeepSeek API")
        else:
            logger.warning(f"⚠️ Версия OpenAI {openai.__version__} может быть несовместима")
            logger.warning("Рекомендуемая версия: openai==1.12.0")

    except ImportError:
        logger.error("❌ Библиотека openai не установлена!")
        logger.error("Установите: pip install openai==1.12.0")
        return False

    try:
        from handlers.ai_advice_handlers import router as ai_router
        logger.info("✅ Модуль handlers.ai_advice_handlers найден")
        return True
    except ImportError as e:
        logger.error(f"❌ Модуль AI обработчиков не найден: {e}")
        logger.error("Проверьте наличие файла handlers/ai_advice_handlers.py")
        return False


if __name__ == "__main__":
    # Проверяем зависимости перед запуском
    print("\n" + "=" * 50)
    print("🔍 ПРЕДВАРИТЕЛЬНАЯ ПРОВЕРКА СИСТЕМЫ")
    print("=" * 50)

    # Создаем временный логгер для проверки
    check_logger = logging.getLogger("check")
    check_logger.setLevel(logging.INFO)

    # Проверяем AI зависимости
    ai_ready = check_ai_dependencies()

    if ai_ready:
        print("✅ AI зависимости: ВСЕ ГОТОВО")
    else:
        print("⚠️ AI зависимости: ТРЕБУЮТСЯ ДОРАБОТКИ")

    print("=" * 50 + "\n")

    # Настройка asyncio для Windows (если нужно)
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    # Запускаем бота
    asyncio.run(main())