"""
Обработчики для графиков
"""
from aiogram import Router, F
from aiogram.types import Message, BufferedInputFile
from aiogram.filters import Command
from database.db import Database
from services.analytics import AnalyticsService
import logging

logger = logging.getLogger(__name__)
router = Router()


@router.message(F.text == "📈 Графики")
async def cmd_charts(message: Message, db: Database, user: dict):
    """Показать графики"""
    try:
        analytics = AnalyticsService(db)

        # Генерируем график расходов
        chart_image = await analytics.generate_spending_chart(user.id, "month")

        if chart_image:
            # Отправляем изображение
            chart_file = BufferedInputFile(
                chart_image,
                filename=f"spending_chart_{user.id}.png"
            )

            await message.answer_photo(
                chart_file,
                caption="📊 *График расходов по категориям (за месяц)*\n\n"
                        "На графике показано распределение ваших расходов по категориям."
            )
        else:
            await message.answer(
                "📭 *Недостаточно данных для графика*\n\n"
                "Добавьте несколько транзакций с расходами, чтобы увидеть график."
            )

    except Exception as e:
        logger.error(f"Error generating chart: {e}")
        await message.answer("❌ Произошла ошибка при генерации графика")