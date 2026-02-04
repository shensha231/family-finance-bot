import logging
import asyncio
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from handlers import get_all_routers

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


async def main():
    try:
        logger.info("🤖 Запуск Family Finance Bot...")

        if not BOT_TOKEN:
            logger.error("❌ BOT_TOKEN не найден!")
            return

        logger.info(f"✅ Токен: {BOT_TOKEN[:10]}...")

        bot = Bot(token=BOT_TOKEN)
        await bot.delete_webhook(drop_pending_updates=True)

        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)

        routers = get_all_routers()

        for router in routers:
            dp.include_router(router)

        logger.info(f"✅ Загружено роутеров: {len(routers)}")
        logger.info("🚀 Бот запущен! Нажмите Ctrl+C для остановки")

        await dp.start_polling(bot)

    except Exception as e:
        logger.error(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Бот остановлен")
    except Exception as e:
        logger.error(f"💥 Критическая ошибка: {e}")